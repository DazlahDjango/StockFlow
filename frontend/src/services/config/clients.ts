import { createApiClient } from "./createClient";

export const accountsApiClient = createApiClient();
export const warehouseApiClient = createApiClient();

// Future clients — created the same way, when their features come online.
// export const tenantsApiClient = createApiClient({ baseURL: `${env.apiBaseUrl}/tenants/` });
// export const inventoryApiClient = createApiClient({ baseURL: `${env.apiBaseUrl}/inventory/` });