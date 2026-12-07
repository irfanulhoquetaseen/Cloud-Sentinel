import React, { useEffect, useMemo, useRef } from 'react';
import { useQuery } from '@tanstack/react-query';
import { ReactFlow, MarkerType, Position, useNodesInitialized, useReactFlow, type Edge, type Node } from '@xyflow/react';
import '@xyflow/react/dist/style.css';
import { Network } from 'lucide-react';
import type { AgentState } from '../api/types';
import { api } from '../api/client';
import { MetricHint, metric } from '../components/MetricHint';
import { Panel } from '../components/Panel';
import { PageHeader } from '../components/ui';
import { livePoll } from '../utils/live';
import { cyclicEdges, edgeWidth, layoutGraph } from '../utils/fleetGraph';

const FIT = { padding: 0.16, maxZoom: 1.2 };

function FitGraph({ topology }: { topology: string }) {
  const ref = useRef<HTMLSpanElement>(null);
  const { fitView } = useReactFlow();
  const initialized = useNodesInitialized();
  useEffect(() => {
    const canvas = ref.current?.closest('.react-flow');
    if (!initialized || !canvas) return;
    const fit = () => { void fitView(FIT); };
    fit();
    if (typeof ResizeObserver === 'undefined') return;
    const observer = new ResizeObserver(fit);
    observer.observe(canvas);
    return () => observer.disconnect();
  }, [fitView, initialized, topology]);
  return <span ref={ref} hidden />;
}

export const GraphView: React.FC = () => {
  const { data, isLoading, error, refetch } = useQuery({
    queryKey: ['graph', 2],
    queryFn: () => api.getGraph(2),
    refetchInterval: livePoll,
  });

  const { data: fleet } = useQuery({ queryKey: ['fleet'], queryFn: api.getFleet, refetchInterval: livePoll });
  const nodes: Node[] = useMemo(() => {
    const states = new Map<string, AgentState>(fleet?.agents.map(({ agent_id, state }) => [agent_id, state]));
    const graphNodes = [...(data?.nodes ?? [])];
    const known = new Set(graphNodes.map((node) => node.id));
    states.forEach((_, id) => {
      if (!known.has(id)) graphNodes.push({ id, kind: 'agent', label: id });
    });

    return layoutGraph({ nodes: graphNodes, edges: data?.edges ?? [] }).map((node) => {
      const state = states.get(node.id) ?? 'unknown';
      const color = `var(--color-state-${state})`;
      return {
        id: node.id,
        position: { x: node.x, y: node.y },
        data: { label: (
          <>
            <span className="graph-node-kind">{node.kind}</span>
            <strong>{node.label}</strong>
            {node.kind === 'agent' && <span className="graph-node-state" style={{ color }}>{state}</span>}
          </>
        ) },
        sourcePosition: Position.Right,
        targetPosition: Position.Left,
        className: 'fleet-graph-node',
        style: node.kind === 'agent' ? { borderInlineStartColor: color } : undefined,
      };
    });
  }, [data, fleet]);
  const topology = JSON.stringify(nodes.map(({ id, position }) => [id, position.x, position.y]));

  const edges: Edge[] = useMemo(
    () =>
      (data?.edges ?? []).map((e) => ({
        id: `${e.source}->${e.target}`,
        source: e.source,
        target: e.target,
        label: `${e.count} ${e.count === 1 ? 'call' : 'calls'}`,
        markerEnd: { type: MarkerType.ArrowClosed, color: e.in_cycle ? 'var(--color-state-killed)' : 'var(--color-text-muted)' },
        style: {
          stroke: e.in_cycle ? 'var(--color-state-killed)' : 'var(--color-text-muted)',
          strokeWidth: edgeWidth(e),
          strokeDasharray: e.in_cycle ? '7 4' : undefined,
        },
        labelStyle: { fill: 'var(--color-text-primary)', fontFamily: 'var(--font-sans)', fontSize: 13, fontWeight: 600 },
        labelBgStyle: { fill: 'var(--color-surface)' },
      })) as Edge[],
    [data]
  );

  const cycles = cyclicEdges(data?.edges ?? []);

  return (
    <div style={{ display: 'flex', flexDirection: 'column', gap: 'var(--space-6)', width: '100%' }}>
      <PageHeader
        title="Fleet Graph"
        summary={`Which agents call which tools and models, over the last 2 minutes. ${cycles.length ? `${cycles.length} cyclic edge${cycles.length === 1 ? '' : 's'} right now.` : 'No cycles right now.'}`}
      />

      <Panel
        title="Agents, Tools & Models"
        icon={<Network size={18} />}
        loading={isLoading}
        error={error}
        empty={!data?.edges.length}
        emptyTitle="No Graph Yet"
        emptyMessage="Agents, tools and models appear here once spans arrive from the collector."
        onRetry={() => refetch()}
      >
        <div style={{ display: 'flex', flexDirection: 'column', gap: 'var(--space-3)' }}>
          <div
            data-testid="fleet-graph-canvas"
            className="fleet-graph-canvas"
          >
            <ReactFlow
              nodes={nodes}
              edges={edges}
              fitView
              fitViewOptions={FIT}
              minZoom={0.08}
              nodesDraggable={false}
              nodesConnectable={false}
              elementsSelectable={false}
              zoomOnScroll={false}
              panOnDrag={false}
            >
              <FitGraph topology={topology} />
            </ReactFlow>
          </div>
          <div style={{ display: 'flex', gap: 'var(--space-4)', flexWrap: 'wrap', fontFamily: 'var(--font-sans)', fontSize: 'var(--type-micro-size)', color: 'var(--color-text-secondary)' }}>
            <MetricHint detail={metric.calls}>Calls from agents to tools or models</MetricHint>
            <span data-testid="fleet-graph-cycles" style={{ color: cycles.length ? 'var(--color-state-killed)' : undefined, fontWeight: cycles.length ? 700 : 400 }}>
              <MetricHint detail={metric.graphCycles}>
                {cycles.length === 0
                  ? 'no cycles'
                  : `${cycles.length} cyclic edge${cycles.length === 1 ? '' : 's'}: ${cycles.map((c) => `${c.source} → ${c.target}`).join(', ')}`}
              </MetricHint>
            </span>
          </div>
        </div>
      </Panel>
    </div>
  );
};
