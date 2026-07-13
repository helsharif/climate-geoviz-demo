import type {Aggregation, GridCell, Timeseries} from '../types';
import TemperatureChart from './TemperatureChart';
import LoadingOverlay from './LoadingOverlay';

const fmt = (value: number | null) => value == null ? '—' : `${value.toFixed(1)} °C`;

export default function CellDetailsPanel({cell, data, loading, error, aggregation, onAggregation, onClose}: {
  cell: GridCell; data: Timeseries | null; loading: boolean; error: string | null;
  aggregation: Aggregation; onAggregation: (value: Aggregation) => void; onClose: () => void;
}) {
  return <aside className="panel" aria-label="Selected cell details">
    <div className="panel-head"><div><small>SELECTED GRID CELL</small><h2>{cell.cell_id}</h2>
      <p>{cell.latitude.toFixed(4)}° N · {Math.abs(cell.longitude).toFixed(4)}° W</p></div>
      <button className="close" onClick={onClose} aria-label="Close details">×</button></div>
    <label className="select-label">Time aggregation<select value={aggregation} onChange={event => onAggregation(event.target.value as Aggregation)}>
      <option value="monthly">Monthly</option><option value="annual">Annual</option>
    </select></label>
    {loading && <LoadingOverlay message="Loading selected time series…"/>}
    {error && <div className="error">{error}</div>}
    {data && !loading && <><div className="stats">
      <div><span>Period</span><b>{data.time_start}<br/>{data.time_end}</b></div>
      <div><span>Observations</span><b>{data.valid_observation_count.toLocaleString()} valid<br/>{data.missing_observation_count.toLocaleString()} missing</b></div>
      <div><span>Minimum</span><b>{fmt(data.minimum)}</b></div><div><span>Maximum</span><b>{fmt(data.maximum)}</b></div>
      <div><span>Mean</span><b>{fmt(data.mean)}</b></div><div><span>Median</span><b>{fmt(data.median)}</b></div>
    </div><TemperatureChart data={data}/></>}
  </aside>;
}
