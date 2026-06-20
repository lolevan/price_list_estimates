export type Paginated<T> = {
  count: number;
  next: string | null;
  previous: string | null;
  results: T[];
};

export type Supplier = {
  id: string;
  name: string;
  inn?: string;
  currency: string;
  description?: string;
};

export type Product = {
  id: string;
  sku: string;
  name: string;
  normalized_name: string;
  unit: string;
  group: string;
  description?: string;
};

export type PriceList = {
  id: string;
  supplier: string;
  supplier_name: string;
  original_filename: string;
  status: string;
  total_rows: number;
  processed_rows: number;
  success_rows: number;
  error_rows: number;
  error_message: string;
  task_id: string;
};

export type PriceListItem = {
  id: string;
  row_number: number;
  supplier_sku: string;
  raw_name: string;
  unit: string;
  price: string | null;
  currency: string;
  product_group: string;
  catalog_product: string | null;
  catalog_product_name?: string;
  catalog_product_sku?: string;
};

export type Project = {
  id: string;
  name: string;
  customer_name: string;
  description: string;
  status: string;
};

export type Estimate = {
  id: string;
  project: string;
  project_name: string;
  name: string;
  original_filename: string;
  status: string;
  total_rows: number;
  processed_rows: number;
  success_rows: number;
  error_rows: number;
  error_message: string;
  task_id: string;
};

export type EstimateItem = {
  id: string;
  row_number: number;
  item_code: string;
  raw_name: string;
  unit: string;
  quantity: string | null;
  material_price: string | null;
  installation_price: string | null;
  total_price: string | null;
  section: string;
  catalog_product: string | null;
  catalog_product_name?: string;
  catalog_product_sku?: string;
  match_status: string;
  match_confidence: string | null;
  match_source: string;
  match_explanation: string;
  no_match_reason: string;
};

export type ExcelPreview = {
  sheet_name: string;
  max_row: number;
  max_column: number;
  columns: { letter: string; index: number }[];
  rows: unknown[][];
};

export type Mapping = {
  header_row: number;
  data_start_row: number;
  columns: Record<string, string>;
};
