import React, { useEffect, useRef } from "react";

export function CustodyNetwork({ nodes, edges, origin, direction }) {
  const canvas = useRef(null);

  useEffect(() => {
    if (!edges.length) return;
    const context = canvas.current.getContext("2d");
    const levels = new Map([[origin, 0]]);
    for (let pass = 0; pass < nodes.length; pass++) {
      for (const edge of edges) {
        if (levels.has(edge.source) && !levels.has(edge.destination)) {
          levels.set(edge.destination, levels.get(edge.source) + 1);
        }
      }
    }
    const maxLevel = Math.max(...levels.values());
    const indexes = new Map();
    const positions = new Map();
    for (const node of nodes) {
      const level = levels.get(node.id) ?? maxLevel;
      const column = direction === "forward" ? level : maxLevel - level;
      const row = indexes.get(column) || 0;
      indexes.set(column, row + 1);
      positions.set(node.id, { x: 32 + column * 244, y: 24 + row * 84 });
    }
    const width = 252 + maxLevel * 244;
    const height = 40 + Math.max(...indexes.values()) * 84;
    const ratio = window.devicePixelRatio || 1;
    canvas.current.width = width * ratio;
    canvas.current.height = height * ratio;
    canvas.current.style.width = `${width}px`;
    canvas.current.style.height = `${height}px`;
    context.scale(ratio, ratio);
    const style = getComputedStyle(canvas.current);
    const color = (token) => style.getPropertyValue(token).trim();
    for (const [index, edge] of edges.entries()) {
      const start = positions.get(edge.source);
      const end = positions.get(edge.destination);
      const rightward = end.x > start.x;
      const startX = start.x + (rightward ? 184 : 0);
      const endX = end.x + (rightward ? 0 : 184);
      const startY = start.y + 28;
      const endY = end.y + 28;
      const control = startX === endX ? startX + 32 + (index % 3) * 8 : (startX + endX) / 2;
      const arrow = rightward || startX === endX ? -1 : 1;
      context.strokeStyle = color(edge.status === "reversed" ? "--muted" : "--accent");
      context.lineWidth = 1.6;
      context.setLineDash(edge.status === "reversed" ? [4, 4] : []);
      context.beginPath();
      context.moveTo(startX, startY);
      context.bezierCurveTo(control, startY, control, endY, endX, endY);
      context.stroke();
      context.setLineDash([]);
      context.beginPath();
      context.moveTo(endX + arrow * 8, endY - 4);
      context.lineTo(endX, endY);
      context.lineTo(endX + arrow * 8, endY + 4);
      context.stroke();
    }
    for (const node of nodes) {
      const { x, y } = positions.get(node.id);
      context.fillStyle = color("--paper");
      context.strokeStyle = color("--line");
      context.fillRect(x, y, 184, 56);
      context.strokeRect(x, y, 184, 56);
      context.font = "600 14px system-ui";
      context.fillStyle = color("--ink");
      context.fillText(node.party.slice(0, 24), x + 10, y + 22, 164);
      context.font = "13px system-ui";
      context.fillStyle = color("--muted");
      context.fillText(node.name.slice(0, 24), x + 10, y + 40, 164);
    }
  }, [nodes, edges, origin, direction]);

  return edges.length > 0 && <div className="table-region" tabIndex={0} role="region" aria-label="Custody network diagram">
    <canvas ref={canvas} aria-hidden="true" />
  </div>;
}
