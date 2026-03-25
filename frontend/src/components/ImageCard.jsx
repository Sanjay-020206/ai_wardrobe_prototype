import React from 'react';
export default function ImageCard({it}){return (
  <div className="card"><img src={it.url} alt={it.label}/><div className="label">{it.label}</div></div>
)}