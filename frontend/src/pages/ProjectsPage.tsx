import { FormEvent, useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import { createProject, listProjects } from '../api/domain';
import { StatusBadge } from '../components/StatusBadge';
import type { Project } from '../types';

export function ProjectsPage() {
  const [items, setItems] = useState<Project[]>([]);
  const [search, setSearch] = useState('');
  const [form, setForm] = useState({ name: '', customer_name: '', description: '', status: 'draft' });

  async function load() {
    setItems(await listProjects(search));
  }

  useEffect(() => { load(); }, []);

  async function submit(e: FormEvent) {
    e.preventDefault();
    await createProject(form);
    setForm({ name: '', customer_name: '', description: '', status: 'draft' });
    await load();
  }

  return (
    <div className="page-grid">
      <section>
        <div className="page-header">
          <h1>Проекты</h1>
          <div className="searchbox">
            <input placeholder="Название или заказчик" value={search} onChange={(e) => setSearch(e.target.value)} />
            <button onClick={load}>Искать</button>
          </div>
        </div>
        <div className="table-wrap">
          <table>
            <thead><tr><th>Название</th><th>Заказчик</th><th>Статус</th></tr></thead>
            <tbody>
              {items.map((project) => (
                <tr key={project.id}>
                  <td><Link to={`/projects/${project.id}`}>{project.name}</Link></td>
                  <td>{project.customer_name}</td>
                  <td><StatusBadge status={project.status} /></td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </section>

      <form className="card" onSubmit={submit}>
        <h3>Новый проект</h3>
        <label>Название<input required value={form.name} onChange={(e) => setForm({ ...form, name: e.target.value })} /></label>
        <label>Заказчик<input value={form.customer_name} onChange={(e) => setForm({ ...form, customer_name: e.target.value })} /></label>
        <label>Статус
          <select value={form.status} onChange={(e) => setForm({ ...form, status: e.target.value })}>
            <option value="draft">draft</option><option value="active">active</option><option value="completed">completed</option><option value="archived">archived</option>
          </select>
        </label>
        <label>Описание<textarea value={form.description} onChange={(e) => setForm({ ...form, description: e.target.value })} /></label>
        <button>Создать</button>
      </form>
    </div>
  );
}
