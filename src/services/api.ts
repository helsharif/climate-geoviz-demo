import type {Aggregation, GridCell, Metadata, Timeseries} from '../types';

interface Manifest {metadata: Metadata; cells: GridCell[]; monthly_dates: string[]; annual_dates: string[]}
let manifestPromise: Promise<Manifest> | null = null;
const base = import.meta.env.BASE_URL;

const manifest = () => manifestPromise ??= fetch(`${base}data/manifest.json`).then(response => {
  if (!response.ok) throw new Error(`Static data request failed (${response.status})`);
  return response.json() as Promise<Manifest>;
});

export const getMetadata = async () => (await manifest()).metadata;
export const getGrid = async () => (await manifest()).cells;

export async function getTimeseries(cellId: string, aggregation: Aggregation): Promise<Timeseries> {
  const data = await manifest();
  const cell = data.cells.find(item => item.cell_id === cellId);
  if (!cell) throw new Error('Grid cell not found');
  const response = await fetch(`${base}data/shards/shard_${String(cell.data_shard).padStart(3, '0')}.bin`);
  if (!response.ok) throw new Error(`Cell data request failed (${response.status})`);
  const shard = new Float32Array(await response.arrayBuffer());
  const monthlyCount = data.monthly_dates.length;
  const recordSize = monthlyCount + data.annual_dates.length;
  const all = shard.subarray(cell.data_index * recordSize, (cell.data_index + 1) * recordSize);
  const source = aggregation === 'monthly' ? all.subarray(0, monthlyCount) : all.subarray(monthlyCount);
  const dates = aggregation === 'monthly' ? data.monthly_dates : data.annual_dates;
  const finite = Array.from(source).filter(Number.isFinite);
  const sorted = [...finite].sort((a, b) => a - b);
  const middle = Math.floor(sorted.length / 2);
  const median = sorted.length ? (sorted.length % 2 ? sorted[middle] : (sorted[middle - 1] + sorted[middle]) / 2) : null;
  return {
    cell_id: cellId, latitude: cell.latitude, longitude: cell.longitude, units: data.metadata.units, aggregation,
    time_start: dates[0], time_end: dates[dates.length - 1], valid_observation_count: finite.length,
    missing_observation_count: source.length - finite.length, minimum: finite.length ? Math.min(...finite) : null,
    maximum: finite.length ? Math.max(...finite) : null,
    mean: finite.length ? finite.reduce((sum, value) => sum + value, 0) / finite.length : null, median,
    dates, values: Array.from(source, value => Number.isFinite(value) ? value : null),
  };
}
