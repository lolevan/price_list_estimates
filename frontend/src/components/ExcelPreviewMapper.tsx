import { useMemo, useState } from 'react';
import type { ExcelPreview, Mapping } from '../types';

export type MappingField = {
  key: string;
  label: string;
  required?: boolean;
};

type Props = {
  preview: ExcelPreview;
  fields: MappingField[];
  onSubmit: (mapping: Mapping) => void;
};

export function ExcelPreviewMapper({ preview, fields, onSubmit }: Props) {
  const [dataStartRow, setDataStartRow] = useState(2);
  const [columns, setColumns] = useState<Record<string, string>>({});

  const requiredMissing = useMemo(() => fields.some((field) => field.required && !columns[field.key]), [fields, columns]);

  function submit() {
    onSubmit({
      header_row: Math.max(1, dataStartRow - 1),
      data_start_row: dataStartRow,
      columns,
    });
  }

  return (
    <div className="card">
      <h3>Превью Excel</h3>
      <p className="muted">Лист: {preview.sheet_name}. Строк: {preview.max_row}. Колонок: {preview.max_column}.</p>

      <label>
        Строка начала данных
        <input type="number" min={1} value={dataStartRow} onChange={(e) => setDataStartRow(Number(e.target.value))} />
      </label>

      <div className="mapping-grid">
        {fields.map((field) => (
          <label key={field.key}>
            {field.label}{field.required ? ' *' : ''}
            <select value={columns[field.key] || ''} onChange={(e) => setColumns({ ...columns, [field.key]: e.target.value })}>
              <option value="">Не использовать</option>
              {preview.columns.map((col) => (
                <option key={col.letter} value={col.letter}>{col.letter}</option>
              ))}
            </select>
          </label>
        ))}
      </div>

      <div className="table-wrap">
        <table>
          <thead>
            <tr>{preview.columns.map((col) => <th key={col.letter}>{col.letter}</th>)}</tr>
          </thead>
          <tbody>
            {preview.rows.map((row, idx) => (
              <tr key={idx} className={idx + 1 === dataStartRow ? 'selected-row' : ''}>
                {preview.columns.map((col, cidx) => <td key={col.letter}>{String(row[cidx] ?? '')}</td>)}
              </tr>
            ))}
          </tbody>
        </table>
      </div>

      <button disabled={requiredMissing} onClick={submit}>Запустить парсинг</button>
      {requiredMissing && <p className="error">Заполни обязательные поля.</p>}
    </div>
  );
}
