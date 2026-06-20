import { useEffect, useMemo, useState } from 'react';
import { useParams } from 'react-router-dom';
import {
  getEstimate,
  getEstimateStatus,
  listEstimateItems,
  listProducts,
  manualMatchEstimateItem,
  markEstimateItemNoMatch,
  matchEstimate,
  rematchEstimateItem,
} from '../api/domain';
import { ConfidenceBadge, StatusBadge } from '../components/StatusBadge';
import type { Estimate, EstimateItem, Product } from '../types';

export function EstimateDetailPage() {
  const { id = '' } = useParams();
  const [estimate, setEstimate] = useState<Estimate | null>(null);
  const [items, setItems] = useState<EstimateItem[]>([]);
  const [products, setProducts] = useState<Product[]>([]);
  const [productSearch, setProductSearch] = useState('');
  const [productsLoading, setProductsLoading] = useState(false);
  const [isMatching, setIsMatching] = useState(false);
  const [message, setMessage] = useState('');

  const [activeItem, setActiveItem] = useState<EstimateItem | null>(null);
  const [modalSearch, setModalSearch] = useState('');
  const [modalProducts, setModalProducts] = useState<Product[]>([]);
  const [selectedProductId, setSelectedProductId] = useState('');
  const [modalLoading, setModalLoading] = useState(false);

  const matchedStats = useMemo(() => {
    const total = items.length;
    const matched = items.filter((item) => ['auto_matched', 'manually_matched'].includes(item.match_status)).length;
    const review = items.filter((item) => item.match_status === 'needs_review').length;
    const noMatch = items.filter((item) => item.match_status === 'no_match').length;
    const notMatched = items.filter((item) => item.match_status === 'not_matched').length;
    return { total, matched, review, noMatch, notMatched };
  }, [items]);

  async function load() {
    setEstimate(await getEstimate(id));
    setItems(await listEstimateItems(id));
  }

  async function loadProducts(searchText = productSearch) {
    setProductsLoading(true);
    try {
      const loaded = await listProducts(searchText);
      setProducts(loaded);
      setMessage(`Найдено товаров: ${loaded.length}`);
    } finally {
      setProductsLoading(false);
    }
  }

  useEffect(() => {
    load();
    loadProducts('');
  }, [id]);

  async function startMatch() {
    setIsMatching(true);
    setMessage('Сопоставление запущено. Жду результат Celery-задачи...');
    try {
      await matchEstimate(id);
      await poll();
      setMessage('Сопоставление завершено. Таблица обновлена.');
    } finally {
      setIsMatching(false);
    }
  }

  async function poll() {
    for (let i = 0; i < 80; i += 1) {
      const status = await getEstimateStatus(id);
      setEstimate(status);
      setItems(await listEstimateItems(id));
      if (['matched', 'failed'].includes(status.status)) return;
      await new Promise((resolve) => setTimeout(resolve, 1500));
    }
  }

  async function confirmCurrentMatch(item: EstimateItem) {
    if (!item.catalog_product) {
      openMatchModal(item);
      return;
    }

    const updated = await manualMatchEstimateItem(item.id, item.catalog_product);
    setItems((current) => current.map((row) => (row.id === updated.id ? updated : row)));
    setMessage(`Позиция ${item.row_number} подтверждена вручную.`);
  }

  async function noMatch(item: EstimateItem) {
    const confirmed = window.confirm(`Отметить позицию "${item.raw_name}" как "без соответствия"?`);
    if (!confirmed) return;

    const updated = await markEstimateItemNoMatch(item.id, 'Отмечено пользователем.');
    setItems((current) => current.map((row) => (row.id === updated.id ? updated : row)));
    setMessage(`Позиция ${item.row_number} отмечена как без соответствия.`);
  }

  async function rematch(item: EstimateItem) {
    const updated = await rematchEstimateItem(item.id);
    setItems((current) => current.map((row) => (row.id === updated.id ? updated : row)));
    setMessage(`Позиция ${item.row_number} пересопоставлена.`);
  }

  async function openMatchModal(item: EstimateItem) {
    setActiveItem(item);
    setSelectedProductId(item.catalog_product || '');
    setModalSearch(item.raw_name);
    setModalLoading(true);
    try {
      setModalProducts(await listProducts(item.raw_name));
    } finally {
      setModalLoading(false);
    }
  }

  function closeMatchModal() {
    setActiveItem(null);
    setModalSearch('');
    setModalProducts([]);
    setSelectedProductId('');
  }

  async function searchProductsInModal() {
    setModalLoading(true);
    try {
      setModalProducts(await listProducts(modalSearch));
    } finally {
      setModalLoading(false);
    }
  }

  async function saveManualMatch() {
    if (!activeItem || !selectedProductId) return;

    const updated = await manualMatchEstimateItem(activeItem.id, selectedProductId);
    setItems((current) => current.map((row) => (row.id === updated.id ? updated : row)));
    setMessage(`Позиция ${activeItem.row_number} привязана к товару вручную.`);
    closeMatchModal();
  }

  return (
    <div>
      <div className="page-header">
        <div>
          <h1>{estimate?.name}</h1>
          <p className="muted">Файл: {estimate?.original_filename}. Проект: {estimate?.project_name}</p>
        </div>
        <button disabled={isMatching || estimate?.status === 'matching'} onClick={startMatch}>
          {isMatching || estimate?.status === 'matching' ? 'Сопоставление...' : 'Запустить сопоставление'}
        </button>
      </div>

      {estimate && (
        <div className="card compact">
          <StatusBadge status={estimate.status} />
          <span className="muted"> Прогресс: {estimate.processed_rows}/{estimate.total_rows}. Ошибки: {estimate.error_rows}. {estimate.error_message}</span>
        </div>
      )}

      <div className="card compact">
        <div className="stats-row">
          <span>Всего: <b>{matchedStats.total}</b></span>
          <span>Сопоставлено: <b>{matchedStats.matched}</b></span>
          <span>Проверить: <b>{matchedStats.review}</b></span>
          <span>Без соответствия: <b>{matchedStats.noMatch}</b></span>
          <span>Не обработано: <b>{matchedStats.notMatched}</b></span>
        </div>
      </div>

      <div className="card">
        <h3>Поиск товаров каталога</h3>
        <div className="searchbox">
          <input
            placeholder="Например: кабель, CBL-001, розетка"
            value={productSearch}
            onChange={(e) => setProductSearch(e.target.value)}
            onKeyDown={(e) => {
              if (e.key === 'Enter') loadProducts();
            }}
          />
          <button disabled={productsLoading} onClick={() => loadProducts()}>
            {productsLoading ? 'Ищу...' : 'Искать товары'}
          </button>
        </div>
        <p className="muted">
          Эта кнопка ищет товары в каталоге для ручного сопоставления. Найденные товары отображаются ниже и используются в модальном окне “Изменить”.
        </p>
        <div className="product-results">
          {products.length === 0 ? (
            <span className="muted">Товары не найдены. Сначала создай товары в каталоге.</span>
          ) : (
            products.slice(0, 12).map((product) => (
              <span className="product-pill" key={product.id}>{product.sku} — {product.name}</span>
            ))
          )}
        </div>
        {message ? <p className="muted">{message}</p> : null}
      </div>

      <section className="card">
        <h3>Позиции сметы</h3>
        <div className="table-wrap wide">
          <table>
            <thead>
              <tr>
                <th>#</th>
                <th>Код</th>
                <th>Название</th>
                <th>Ед.</th>
                <th>Кол-во</th>
                <th>Материалы</th>
                <th>Монтаж</th>
                <th>Товар</th>
                <th>Confidence</th>
                <th>Источник</th>
                <th>Статус</th>
                <th>Действия</th>
              </tr>
            </thead>
            <tbody>
              {items.map((item) => (
                <tr key={item.id} className={`match-row row-${item.match_status}`}>
                  <td>{item.row_number}</td>
                  <td>{item.item_code}</td>
                  <td title={item.match_explanation}>{item.raw_name}</td>
                  <td>{item.unit}</td>
                  <td>{item.quantity}</td>
                  <td>{item.material_price}</td>
                  <td>{item.installation_price}</td>
                  <td>{item.catalog_product_name ? `${item.catalog_product_sku} — ${item.catalog_product_name}` : '—'}</td>
                  <td><ConfidenceBadge confidence={item.match_confidence} /></td>
                  <td>{item.match_source}</td>
                  <td><StatusBadge status={item.match_status} /></td>
                  <td className="actions-cell compact-actions">
                    <button disabled={!item.catalog_product} onClick={() => confirmCurrentMatch(item)}>Подтвердить</button>
                    <button className="button-secondary" onClick={() => openMatchModal(item)}>Изменить</button>
                    <button className="button-secondary" onClick={() => rematch(item)}>AI/fuzzy</button>
                    <button className="button-danger" onClick={() => noMatch(item)}>Без соответствия</button>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </section>

      {activeItem && (
        <div className="modal-backdrop" onMouseDown={closeMatchModal}>
          <div className="modal" onMouseDown={(e) => e.stopPropagation()}>
            <div className="modal-header">
              <div>
                <h3>Ручное сопоставление</h3>
                <p className="muted">Позиция #{activeItem.row_number}: {activeItem.raw_name}</p>
              </div>
              <button className="button-secondary" onClick={closeMatchModal}>Закрыть</button>
            </div>

            <div className="searchbox">
              <input value={modalSearch} onChange={(e) => setModalSearch(e.target.value)} />
              <button disabled={modalLoading} onClick={searchProductsInModal}>{modalLoading ? 'Ищу...' : 'Искать'}</button>
            </div>

            <div className="modal-product-list">
              {modalProducts.length === 0 ? (
                <p className="muted">Товары не найдены.</p>
              ) : (
                modalProducts.map((product) => (
                  <label className="product-choice" key={product.id}>
                    <input
                      type="radio"
                      name="manual-product"
                      value={product.id}
                      checked={selectedProductId === product.id}
                      onChange={(e) => setSelectedProductId(e.target.value)}
                    />
                    <span><b>{product.sku}</b> — {product.name} · {product.unit || '—'} · {product.group || '—'}</span>
                  </label>
                ))
              )}
            </div>

            <div className="modal-actions">
              <button disabled={!selectedProductId} onClick={saveManualMatch}>Привязать товар</button>
              <button className="button-secondary" onClick={closeMatchModal}>Отмена</button>
            </div>
          </div>
        </div>
      )}
    </div>
  );
}
