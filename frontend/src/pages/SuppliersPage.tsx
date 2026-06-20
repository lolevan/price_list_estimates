import { FormEvent, useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import { createSupplier, listSuppliers } from '../api/domain';
import type { Supplier } from '../types';

export function SuppliersPage() {
  const [items, setItems] = useState<Supplier[]>([]);
  const [search, setSearch] = useState('');
  const [form, setForm] = useState({ name: '', inn: '', currency: 'RUB', description: '' });

  async function load() {
    setItems(await listSuppliers(search));
  }

  useEffect(() => { load(); }, []);

  async function submit(e: FormEvent) {
    e.preventDefault();
    await createSupplier(form);
    setForm({ name: '', inn: '', currency: 'RUB', description: '' });
    await load();
  }

  return (
    <div className="page-grid">
      <section>
        <div className="page-header">
          <h1>Поставщики</h1>
          <div className="searchbox">
            <input placeholder="Поиск" value={search} onChange={(e) => setSearch(e.target.value)} />
            <button onClick={load}>Искать</button>
          </div>
        </div>
        <div className="table-wrap">
          <table>
            <thead><tr><th>Название</th><th>ИНН</th><th>Валюта</th></tr></thead>
            <tbody>
              {items.map((supplier) => (
                <tr key={supplier.id}>
                  <td><Link to={`/suppliers/${supplier.id}`}>{supplier.name}</Link></td>
                  <td>{supplier.inn}</td>
                  <td>{supplier.currency}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </section>

      <form className="card" onSubmit={submit}>
        <h3>Новый поставщик</h3>
        <label>Название<input required value={form.name} onChange={(e) => setForm({ ...form, name: e.target.value })} /></label>
        <label>ИНН<input value={form.inn} onChange={(e) => setForm({ ...form, inn: e.target.value })} /></label>
        <label>Валюта
          <select value={form.currency} onChange={(e) => setForm({ ...form, currency: e.target.value })}>
            <option>RUB</option><option>USD</option><option>EUR</option><option>CNY</option>
          </select>
        </label>
        <label>Описание<textarea value={form.description} onChange={(e) => setForm({ ...form, description: e.target.value })} /></label>
        <button>Создать</button>
      </form>
    </div>
  );
}
