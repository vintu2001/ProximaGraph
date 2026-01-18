import { useRef, useMemo, useCallback } from 'react'
import ForceGraph2D from 'react-force-graph-2d'

const CLUSTER_COLORS = [
  '#6366F1', '#0EA5E9', '#22C55E', '#EAB308', '#F97316',
  '#EC4899', '#8B5CF6', '#14B8A6', '#F43F5E', '#84CC16',
  '#06B6D4', '#A855F7', '#10B981', '#F59E0B', '#3B82F6',
  '#EF4444', '#D946EF', '#64748B', '#78716C', '#0891B2',
]

const MAX_NODES = 300

export default function NetworkGraph({ graphData, onNodeClick }) {
  const fgRef = useRef()

  const cappedData = useMemo(() => {
    if (!graphData) return { nodes: [], links: [] }
    const nodes = graphData.nodes.slice(0, MAX_NODES)
    const nodeIds = new Set(nodes.map(n => n.id))
    const links = graphData.links.filter(
      l => nodeIds.has(l.source) && nodeIds.has(l.target)
    )
    return { nodes, links }
  }, [graphData])

  const nodeCanvasObject = useCallback((node, ctx, globalScale) => {
    const radius = Math.max(3, Math.log1p(node.follower_count ?? 10) * 1.2)
    ctx.beginPath()
    ctx.arc(node.x, node.y, radius, 0, 2 * Math.PI)
    ctx.fillStyle = CLUSTER_COLORS[node.group % CLUSTER_COLORS.length]
    ctx.fill()

    if (globalScale >= 0.8) {
      const label = node.name ?? node.id
      const fontSize = 10 / globalScale
      ctx.font = `${fontSize}px Inter, sans-serif`
      ctx.fillStyle = '#F1F5F9'
      ctx.textAlign = 'center'
      ctx.fillText(label, node.x, node.y + radius + fontSize)
    }
  }, [])

  return (
    <ForceGraph2D
      ref={fgRef}
      graphData={cappedData}
      nodeCanvasObject={nodeCanvasObject}
      nodeCanvasObjectMode={() => 'replace'}
      linkColor={() => 'rgba(99,102,241,0.3)'}
      linkWidth={link => (link.weight ?? 0.5) * 2}
      backgroundColor="#0F172A"
      onNodeClick={onNodeClick}
      cooldownTicks={100}
      enableNodeDrag
    />
  )
}
