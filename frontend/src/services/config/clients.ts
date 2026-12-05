import { createApiClient } from "./createClient";

export const accountsApiClient = createApiClient();
export const warehouseApiClient = createApiClient();
export const tenantsApiClient = createApiClient();
export const catalogApiClient = createApiClient();

// Future clients — created the same way, when their features come online.
// export const inventoryApiClient = createApiClient({ baseURL: `${env.apiBaseUrl}/inventory/` });