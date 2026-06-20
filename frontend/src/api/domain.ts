import { api, unwrapList } from './client';
import type { Estimate, EstimateItem, ExcelPreview, Mapping, PriceList, PriceListItem, Product, Project, Supplier } from '../types';

export async function listSuppliers(search = ''): Promise<Supplier[]> {
  const res = await api.get('/suppliers/', { params: search ? { search } : {} });
  return unwrapList<Supplier>(res.data);
}

export async function createSupplier(payload: Partial<Supplier>): Promise<Supplier> {
  const res = await api.post('/suppliers/', payload);
  return res.data;
}

export async function getSupplier(id: string): Promise<Supplier> {
  const res = await api.get(`/suppliers/${id}/`);
  return res.data;
}

export async function listProducts(search = ''): Promise<Product[]> {
  const res = await api.get('/products/', { params: search ? { search } : {} });
  return unwrapList<Product>(res.data);
}

export async function createProduct(payload: Partial<Product>): Promise<Product> {
  const res = await api.post('/products/', payload);
  return res.data;
}

export async function listProjects(search = ''): Promise<Project[]> {
  const res = await api.get('/projects/', { params: search ? { search } : {} });
  return unwrapList<Project>(res.data);
}

export async function createProject(payload: Partial<Project>): Promise<Project> {
  const res = await api.post('/projects/', payload);
  return res.data;
}

export async function getProject(id: string): Promise<Project> {
  const res = await api.get(`/projects/${id}/`);
  return res.data;
}

export async function listSupplierPriceLists(supplierId: string): Promise<PriceList[]> {
  const res = await api.get(`/suppliers/${supplierId}/price-lists/`);
  return res.data;
}

export async function uploadPriceList(supplierId: string, file: File): Promise<PriceList> {
  const form = new FormData();
  form.append('file', file);
  const res = await api.post(`/suppliers/${supplierId}/price-lists/upload/`, form);
  return res.data;
}

export async function previewPriceList(id: string): Promise<ExcelPreview> {
  const res = await api.post(`/price-lists/${id}/preview/`);
  return res.data;
}

export async function parsePriceList(id: string, mapping: Mapping): Promise<{ task_id: string; status: string }> {
  const res = await api.post(`/price-lists/${id}/parse/`, { mapping });
  return res.data;
}

export async function getPriceListStatus(id: string): Promise<PriceList> {
  const res = await api.get(`/price-lists/${id}/status/`);
  return res.data;
}

export async function listPriceListItems(id: string): Promise<PriceListItem[]> {
  const res = await api.get(`/price-lists/${id}/items/`);
  return unwrapList<PriceListItem>(res.data);
}

export async function listProjectEstimates(projectId: string): Promise<Estimate[]> {
  const res = await api.get(`/projects/${projectId}/estimates/`);
  return res.data;
}

export async function uploadEstimate(projectId: string, file: File, name?: string): Promise<Estimate> {
  const form = new FormData();
  form.append('file', file);
  if (name) form.append('name', name);
  const res = await api.post(`/projects/${projectId}/estimates/upload/`, form);
  return res.data;
}

export async function getEstimate(id: string): Promise<Estimate> {
  const res = await api.get(`/estimates/${id}/`);
  return res.data;
}

export async function previewEstimate(id: string): Promise<ExcelPreview> {
  const res = await api.post(`/estimates/${id}/preview/`);
  return res.data;
}

export async function parseEstimate(id: string, mapping: Mapping): Promise<{ task_id: string; status: string }> {
  const res = await api.post(`/estimates/${id}/parse/`, { mapping });
  return res.data;
}

export async function matchEstimate(id: string): Promise<{ task_id: string; status: string }> {
  const res = await api.post(`/estimates/${id}/match/`);
  return res.data;
}

export async function getEstimateStatus(id: string): Promise<Estimate> {
  const res = await api.get(`/estimates/${id}/status/`);
  return res.data;
}

export async function listEstimateItems(id: string): Promise<EstimateItem[]> {
  const res = await api.get(`/estimates/${id}/items/`);
  return unwrapList<EstimateItem>(res.data);
}

export async function manualMatchEstimateItem(itemId: string, productId: string): Promise<EstimateItem> {
  const res = await api.patch(`/estimate-items/${itemId}/match/`, { catalog_product: productId });
  return res.data;
}

export async function markEstimateItemNoMatch(itemId: string, reason = ''): Promise<EstimateItem> {
  const res = await api.patch(`/estimate-items/${itemId}/mark-no-match/`, { reason });
  return res.data;
}

export async function rematchEstimateItem(itemId: string): Promise<EstimateItem> {
  const res = await api.post(`/estimate-items/${itemId}/rematch/`);
  return res.data;
}
