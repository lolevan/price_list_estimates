import { useEffect, useState } from 'react';
import { useParams } from 'react-router-dom';
import {
  getPriceListStatus,
  getSupplier,
  listPriceListItems,
  listSupplierPriceLists,
  parsePriceList,
  previewPriceList,
  uploadPriceList,
} from '../api/domain';
import { ExcelPreviewMapper } from '../components/ExcelPreviewMapper';
import { StatusBadge } from '../components/StatusBadge';
import type { ExcelPreview, PriceList, PriceListItem, Supplier } from '../types';

const priceFields = [
  { key: 'supplier_sku', label: 'Артикул поставщика' },
  { key: 'name', label: 'Наименование', required: true },
  { key: 'unit', label: 'Ед. изм.' },
  { key: 'price', label: 'Цена' },
  { key: 'currency', label: 'Валюта' },
  { key: 'product_group', label: 'Группа' },
];

export function SupplierDetailPage() {
  const { id = '' } = useParams();
  const [supplier, setSupplier] = useState<Supplier | null>(null);
  const [priceLists, setPriceLists] = useState<PriceList[]>([]);
  const [selected, setSelected] = useState<PriceList | null>(null);
  const [items, setItems] = useState<PriceListItem[]>([]);
  const [preview, setPreview] = useState<ExcelPreview | null>(null);
  const [file, setFile] = useState<File | null>(null);

  async function load() {
    setSupplier(await getSupplier(id));
    setPriceLists(await listSupplierPriceLists(id));
  }

  useEffect(() => { load(); }, [id]);

  async function upload() {
    if (!file) return;
    const created = await uploadPriceList(id, file);
    setSelected(created);
    setPreview(await previewPriceList(created.id));
    await load();
  }

  async function openPreview(pl: PriceList) {
    setSelected(pl);
    setPreview(await previewPriceList(pl.id));
    setItems([]);
  }

  async function startParse(mapping: any) {
    if (!selected) return;
    await parsePriceList(selected.id, mapping);
    poll(selected.id);
  }

  async function poll(priceListId: string) {
    for (let i = 0; i < 60; i += 1) {
      const status = await getPriceListStatus(priceListId);
      setSelected(status);
      await load();
      if (['parsed', 'failed', 'cancelled'].includes(status.status)) {
        if (status.status === 'parsed') setItems(await listPriceListItems(priceListId));
        return;
      }
      await new Promise((resolve) => setTimeout(resolve, 1500));
    }
  }

  async function showItems(pl: PriceList) {
    setSelected(pl);
    setItems(await listPriceListItems(pl.id));
    setPreview(null);
  }

  return (
    <div>
      <h1>{supplier?.name}</h1>
      <p className="muted">ИНН: {supplier?.inn || '—'} · Валюта: {supplier?.currency}</p>

      <div className="card">
        <h3>Загрузка прайс-листа</h3>
        <input type="file" accept=".xlsx" onChange={(e) => setFile(e.target.files?.[0] || null)} />
        <button disabled={!file} onClick={upload}>Загрузить и открыть превью</button>
      </div>

      <section className="card">
        <h3>Прайс-листы</h3>
        <div className="table-wrap">
          <table>
            <thead><tr><th>Файл</th><th>Статус</th><th>Прогресс</th><th>Действия</th></tr></thead>
            <tbody>
              {priceLists.map((pl) => (
                <tr key={pl.id}>
                  <td>{pl.original_filename}</td>
                  <td><StatusBadge status={pl.status} /></td>
                  <td>{pl.processed_rows}/{pl.total_rows} · ok {pl.success_rows} · err {pl.error_rows}</td>
                  <td>
                    <button onClick={() => openPreview(pl)}>Превью</button>
                    <button onClick={() => showItems(pl)}>Строки</button>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </section>

      {selected && <p className="muted">Выбран файл: {selected.original_filename}. Статус: {selected.status}. {selected.error_message}</p>}
      {preview && <ExcelPreviewMapper preview={preview} fields={priceFields} onSubmit={startParse} />}

      {items.length > 0 && (
        <section className="card">
          <h3>Строки прайс-листа</h3>
          <div className="table-wrap">
            <table>
              <thead><tr><th>#</th><th>Артикул</th><th>Название</th><th>Ед.</th><th>Цена</th><th>Группа</th></tr></thead>
              <tbody>{items.map((item) => (
                <tr key={item.id}>
                  <td>{item.row_number}</td><td>{item.supplier_sku}</td><td>{item.raw_name}</td><td>{item.unit}</td><td>{item.price} {item.currency}</td><td>{item.product_group}</td>
                </tr>
              ))}</tbody>
            </table>
          </div>
        </section>
      )}
    </div>
  );
}
