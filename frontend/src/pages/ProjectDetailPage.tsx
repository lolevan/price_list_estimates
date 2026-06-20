import { useEffect, useState } from 'react';
import { Link, useParams } from 'react-router-dom';
import { getProject, listProjectEstimates, parseEstimate, previewEstimate, uploadEstimate, getEstimateStatus } from '../api/domain';
import { ExcelPreviewMapper } from '../components/ExcelPreviewMapper';
import { StatusBadge } from '../components/StatusBadge';
import type { Estimate, ExcelPreview, Project } from '../types';

const estimateFields = [
  { key: 'item_code', label: 'Артикул/код' },
  { key: 'name', label: 'Наименование', required: true },
  { key: 'unit', label: 'Ед. изм.' },
  { key: 'quantity', label: 'Количество' },
  { key: 'material_price', label: 'Цена материалов' },
  { key: 'installation_price', label: 'Цена монтажа' },
  { key: 'total_price', label: 'Итого' },
  { key: 'section', label: 'Раздел' },
];

export function ProjectDetailPage() {
  const { id = '' } = useParams();
  const [project, setProject] = useState<Project | null>(null);
  const [estimates, setEstimates] = useState<Estimate[]>([]);
  const [selected, setSelected] = useState<Estimate | null>(null);
  const [preview, setPreview] = useState<ExcelPreview | null>(null);
  const [file, setFile] = useState<File | null>(null);
  const [name, setName] = useState('');

  async function load() {
    setProject(await getProject(id));
    setEstimates(await listProjectEstimates(id));
  }

  useEffect(() => { load(); }, [id]);

  async function upload() {
    if (!file) return;
    const created = await uploadEstimate(id, file, name || file.name);
    setSelected(created);
    setPreview(await previewEstimate(created.id));
    await load();
  }

  async function openPreview(estimate: Estimate) {
    setSelected(estimate);
    setPreview(await previewEstimate(estimate.id));
  }

  async function startParse(mapping: any) {
    if (!selected) return;
    await parseEstimate(selected.id, mapping);
    poll(selected.id);
  }

  async function poll(estimateId: string) {
    for (let i = 0; i < 60; i += 1) {
      const status = await getEstimateStatus(estimateId);
      setSelected(status);
      await load();
      if (['parsed', 'matched', 'failed'].includes(status.status)) return;
      await new Promise((resolve) => setTimeout(resolve, 1500));
    }
  }

  return (
    <div>
      <h1>{project?.name}</h1>
      <p className="muted">Заказчик: {project?.customer_name || '—'} · Статус: {project?.status}</p>

      <div className="card">
        <h3>Загрузка сметы</h3>
        <label>Название сметы<input value={name} onChange={(e) => setName(e.target.value)} /></label>
        <input type="file" accept=".xlsx" onChange={(e) => setFile(e.target.files?.[0] || null)} />
        <button disabled={!file} onClick={upload}>Загрузить и открыть превью</button>
      </div>

      <section className="card">
        <h3>Сметы проекта</h3>
        <div className="table-wrap">
          <table>
            <thead><tr><th>Название</th><th>Файл</th><th>Статус</th><th>Прогресс</th><th>Действия</th></tr></thead>
            <tbody>
              {estimates.map((estimate) => (
                <tr key={estimate.id}>
                  <td><Link to={`/estimates/${estimate.id}`}>{estimate.name}</Link></td>
                  <td>{estimate.original_filename}</td>
                  <td><StatusBadge status={estimate.status} /></td>
                  <td>{estimate.processed_rows}/{estimate.total_rows} · ok {estimate.success_rows} · err {estimate.error_rows}</td>
                  <td><button onClick={() => openPreview(estimate)}>Превью</button></td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </section>

      {selected && <p className="muted">Выбрана смета: {selected.name}. Статус: {selected.status}. {selected.error_message}</p>}
      {preview && <ExcelPreviewMapper preview={preview} fields={estimateFields} onSubmit={startParse} />}
    </div>
  );
}
