import React, { useEffect, useMemo } from 'react';
import { useQuery } from '@tanstack/react-query';
import { BaseEdge, ReactFlow, MarkerType, Position, getBezierPath, useReactFlow, useStore, type Edge, type EdgeProps, type Node } from '@xyflow/react';
import '@xyflow/react/dist/style.css';
import { Network } from 'lucide-react';
import type { AgentState } from '../api/types';
import { api } from '../api/client';
import { MetricHint, metric } from '../components/MetricHint';
import { Panel } from '../components/Panel';
import { PageHeader } from '../components/ui';
import { livePoll } from '../utils/live';
import { cyclicEdges, edgeWidth, layoutGraph } from '../utils/fleetGraph';

const FIT = { padding: 0.16 };

type CallEdge = Edge<{ labelOffset: number }, 'call'>;

function CallEdgeView(props: EdgeProps<CallEdge>) {
  const [path] = getBezierPath(props);
  // Keep labels in the gap before the tool column, including calls that end at a model.
  return (
    <BaseEdge
      id={props.id}
      path={path}
      labelX={props.sourceX + 52}
      labelY={props.sourceY + (props.data?.labelOffset ?? 0)}
      label={props.label}
      labelStyle={props.labelStyle}
      labelBgStyle={props.labelBgStyle}
      markerEnd={props.markerEnd}
      style={props.style}
    />
  );
}

const EDGE_TYPES = { call: CallEdgeView };

function FitGraph({ topology }: { topology: string }) {
  const { fitBounds, getNodes, getNodesBounds, viewportInitialized } = useReactFlow();
  const width = useStore((state) => state.width);
  const height = useStore((state) => state.height);
  useEffect(() => {
    if (viewportInitialized && width > 0 && height > 0) {
      void fitBounds(getNodesBounds(getNodes()), FIT);
    }
  }, [fitBounds, getNodes, getNodesBounds, height, topology, viewportInitialized, width]);
  return null;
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
        width: 190,
        height: 76,
        position: { x: node.x, y: node.y },
        data: { label: (
          <>
            <span className="graph-node-kind">{node.kind}</span>
            <strong title={node.label}>{node.label}</strong>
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

  const edges: CallEdge[] = useMemo(() => {
    const grouped = new Map<string, string[]>();
    for (const edge of data?.edges ?? []) {
      const targets = grouped.get(edge.source) ?? [];
      targets.push(edge.target);
      grouped.set(edge.source, targets);
    }
    for (const targets of grouped.values()) targets.sort();
    return (data?.edges ?? []).map((e) => {
      const targets = grouped.get(e.source)!;
      const labelOffset = (targets.indexOf(e.target) - (targets.length - 1) / 2) * 16;
      return {
        id: `${e.source}->${e.target}`,
        type: 'call',
        data: { labelOffset },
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
      };
    });
  }, [data]);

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
              edgeTypes={EDGE_TYPES}
              fitView
              fitViewOptions={FIT}
              minZoom={0.08}
              maxZoom={1.2}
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
