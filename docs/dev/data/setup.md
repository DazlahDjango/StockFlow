The access password in our  .env
STOCKFLOW_SEED_PASSWORD=Stock@2026!flow


(flow) PS C:\Users\Dazlah Administrator\Desktop\project\StockFlow> .\flow\Scripts\python.exe -m scripts.seed
kifaru-outdoor: tenant_id=1, owner=amina_njoroge_kifaruoutd@example.test, members=11, warehouses=2
  warehouse_id=1, slug=main-distribution
  warehouse_id=2, slug=westlands-branch
  business_owner: amina_njoroge_kifaruoutd@example.test
  system_admin: daniel_otieno_kifaruoutd@example.test
  operations_manager: peter_mwangi_kifaruoutd@example.test
  stock_controller: asha_wanjiku_kifaruoutd@example.test
  warehouse_manager: david_kiptoo_kifaruoutd@example.test
  warehouse_staff: linet_njeri_kifaruoutd@example.test
  procurement_officer: brian_omondi_kifaruoutd@example.test
  sales_representative: faith_mutua_kifaruoutd@example.test
  sales_representative: kevin_ochieng_kifaruoutd@example.test
  finance_staff: mary_chebet_kifaruoutd@example.test
  auditor: john_kamau_kifaruoutd@example.test
maji-fresh: tenant_id=2, owner=peter_kamau_majifresh@example.test, members=11, warehouses=2
  warehouse_id=3, slug=main-distribution
  warehouse_id=4, slug=westlands-branch
  business_owner: peter_kamau_majifresh@example.test
  system_admin: daniel_otieno_majifresh@example.test
  operations_manager: peter_mwangi_majifresh@example.test
  stock_controller: asha_wanjiku_majifresh@example.test
  warehouse_manager: david_kiptoo_majifresh@example.test
  warehouse_staff: linet_njeri_majifresh@example.test
  procurement_officer: brian_omondi_majifresh@example.test
  sales_representative: faith_mutua_majifresh@example.test
  sales_representative: kevin_ochieng_majifresh@example.test
  finance_staff: mary_chebet_majifresh@example.test
  auditor: john_kamau_majifresh@example.test
jua-hardware: tenant_id=3, owner=grace_wekesa_juahardwar@example.test, members=11, warehouses=2
  warehouse_id=5, slug=main-distribution
  warehouse_id=6, slug=westlands-branch
  business_owner: grace_wekesa_juahardwar@example.test
  system_admin: daniel_otieno_juahardwar@example.test
  operations_manager: peter_mwangi_juahardwar@example.test
  stock_controller: asha_wanjiku_juahardwar@example.test
  warehouse_manager: david_kiptoo_juahardwar@example.test
  warehouse_staff: linet_njeri_juahardwar@example.test
  procurement_officer: brian_omondi_juahardwar@example.test
  sales_representative: faith_mutua_juahardwar@example.test
  sales_representative: kevin_ochieng_juahardwar@example.test
  finance_staff: mary_chebet_juahardwar@example.test
  auditor: john_kamau_juahardwar@example.test
(flow) PS C:\Users\Dazlah Administrator\Desktop\project\StockFlow>

## Tenant login

Tenant login requires the tenant slug. `default` is not a seeded tenant.

Use the Kifaru Outdoor tenant:

- URL: `http://127.0.0.1:8000/api/t/kifaru-outdoor/accounts/auth/login/`
- Frontend: `http://localhost:5173/t/kifaru-outdoor/accounts/login`
- Email: `daniel_otieno_kifaruoutd@example.test`
- Password: `Stock@2026!flow`

Other seeded tenant slugs are `maji-fresh` and `jua-hardware`. Each tenant has
its own matching system-admin account:

- `daniel_otieno_majifresh@example.test`
- `daniel_otieno_juahardwar@example.test`