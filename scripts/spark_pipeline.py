from pyspark.sql import SparkSession
from pyspark.sql import functions as F
from pyspark.sql.types import IntegerType
from pyspark.ml.recommendation import ALS
from pyspark.ml.feature import HashingTF, IDF, Tokenizer, StopWordsRemover, StringIndexer
from pyspark.ml.clustering import KMeans
from pyspark.ml import Pipeline

INTERACTIONS_PATH = "../data/interactions.csv"
USERS_PATH = "../data/users.json"
ALS_EMBEDDINGS_OUT = "../data/processed/als_embeddings.parquet"
USER_FEATURES_OUT = "../data/processed/user_features.parquet"
ALS_MODEL_PATH = "../models/als_model"
KMEANS_MODEL_PATH = "../models/kmeans_model"


def build_spark():
    return (
        SparkSession.builder
        .appName("ProximaGraph-Pipeline")
        .config("spark.sql.shuffle.partitions", "200")
        .getOrCreate()
    )


def load_interactions(spark):
    return spark.read.csv(INTERACTIONS_PATH, header=True, inferSchema=True)


def encode_user_ids(df):
    all_ids = (
        df.select(F.col("user_id_1").alias("user_id"))
        .union(df.select(F.col("user_id_2").alias("user_id")))
        .distinct()
    )
    indexer = StringIndexer(inputCol="user_id", outputCol="user_idx").fit(all_ids)
    idx_map = indexer.transform(all_ids)

    df = df.join(
        idx_map.withColumnRenamed("user_id", "user_id_1").withColumnRenamed("user_idx", "user_idx_1"),
        on="user_id_1"
    )
    df = df.join(
        idx_map.withColumnRenamed("user_id", "user_id_2").withColumnRenamed("user_idx", "user_idx_2"),
        on="user_id_2"
    )
    df = df.withColumn("user_idx_1", F.col("user_idx_1").cast(IntegerType()))
    df = df.withColumn("user_idx_2", F.col("user_idx_2").cast(IntegerType()))
    return df, idx_map


def train_als(interactions_df):
    als = ALS(
        maxIter=10,
        rank=50,
        regParam=0.1,
        userCol="user_idx_1",
        itemCol="user_idx_2",
        ratingCol="interaction_weight",
        coldStartStrategy="drop",
    )
    model = als.fit(interactions_df)
    model.save(ALS_MODEL_PATH)
    return model


def load_users(spark):
    return spark.read.json(USERS_PATH)


def build_text_features(users_df):
    users_df = users_df.withColumn(
        "text",
        F.concat_ws(" ", F.col("bio"), F.array_join(F.col("interests"), " "))
    )
    tokenizer = Tokenizer(inputCol="text", outputCol="words_raw")
    remover = StopWordsRemover(inputCol="words_raw", outputCol="words")
    hashing_tf = HashingTF(inputCol="words", outputCol="raw_features", numFeatures=10000)
    idf = IDF(inputCol="raw_features", outputCol="tfidf_features")
    pipeline = Pipeline(stages=[tokenizer, remover, hashing_tf, idf])
    model = pipeline.fit(users_df)
    return model.transform(users_df)


def train_kmeans(featured_df):
    kmeans = KMeans(featuresCol="tfidf_features", predictionCol="cluster_id", k=20, seed=42)
    model = kmeans.fit(featured_df)
    model.save(KMEANS_MODEL_PATH)
    return model.transform(featured_df)


def main():
    spark = build_spark()

    print("Loading interactions...")
    interactions_df = load_interactions(spark)
    interactions_df, idx_map = encode_user_ids(interactions_df)

    print("Training ALS model...")
    als_model = train_als(interactions_df)

    als_factors = als_model.userFactors
    als_with_uuid = als_factors.join(
        idx_map.withColumnRenamed("user_idx", "id"),
        on="id"
    ).select(F.col("user_id"), F.col("features"))
    als_with_uuid.write.mode("overwrite").parquet(ALS_EMBEDDINGS_OUT)
    print(f"ALS embeddings saved to {ALS_EMBEDDINGS_OUT}")

    print("Loading users and building text features...")
    users_df = load_users(spark)
    featured_df = build_text_features(users_df)

    print("Training KMeans...")
    clustered_df = train_kmeans(featured_df)

    output_cols = [
        "user_id", "name", "bio", "location", "interests",
        "age", "follower_count", "is_verified", "cluster_id", "tfidf_features",
    ]
    clustered_df.select(*output_cols).write.mode("overwrite").parquet(USER_FEATURES_OUT)
    print(f"User features saved to {USER_FEATURES_OUT}")

    spark.stop()
    print("Pipeline complete.")


if __name__ == "__main__":
    main()
