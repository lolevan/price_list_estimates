import { FormEvent, useEffect, useState } from 'react';
import { createProduct, listProducts } from '../api/domain';
import type { Product } from '../types';

export function ProductsPage() {
  const [items, setItems] = useState<Product[]>([]);
  const [search, setSearch] = useState('');
  const [form, setForm] = useState({ sku: '', name: '', unit: '', group: '', description: '' });

  async function load() {
    setItems(await listProducts(search));
  }

  useEffect(() => { load(); }, []);

  async function submit(e: FormEvent) {
    e.preventDefault();
    await createProduct(form);
    setForm({ sku: '', name: '', unit: '', group: '', description: '' });
    await load();
  }

  return (
    <div className="page-grid">
      <section>
        <div className="page-header">
          <h1>Каталог товаров</h1>
          <div className="searchbox">
            <input placeholder="Артикул, название, группа" value={search} onChange={(e) => setSearch(e.target.value)} />
            <button onClick={load}>Искать</button>
          </div>
        </div>
        <div className="table-wrap">
          <table>
            <thead><tr><th>Артикул</th><th>Название</th><th>Ед.</th><th>Группа</th></tr></thead>
            <tbody>
              {items.map((product) => (
                <tr key={product.id}>
                  <td>{product.sku}</td><td>{product.name}</td><td>{product.unit}</td><td>{product.group}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </section>

      <form className="card" onSubmit={submit}>
        <h3>Новый товар</h3>
        <label>Артикул<input required value={form.sku} onChange={(e) => setForm({ ...form, sku: e.target.value })} /></label>
        <label>Название<input required value={form.name} onChange={(e) => setForm({ ...form, name: e.target.value })} /></label>
        <label>Ед. изм.<input value={form.unit} onChange={(e) => setForm({ ...form, unit: e.target.value })} /></label>
        <label>Группа<input value={form.group} onChange={(e) => setForm({ ...form, group: e.target.value })} /></label>
        <label>Описание<textarea value={form.description} onChange={(e) => setForm({ ...form, description: e.target.value })} /></label>
        <button>Создать</button>
      </form>
    </div>
  );
}
