# Contributing to StockFlow

StockFlow is proprietary software. Repository access does not grant permission to
copy, publish, redistribute, or use the software outside the authorization
provided by the copyright owner. See [LICENCE](./LICENCE).

## Development setup

1. Use Python 3.12 or newer and Node.js compatible with the frontend's Vite
   version.
2. Create and activate a virtual environment, then install backend dependencies:

   ```powershell
   py -m venv flow
   .\flow\Scripts\Activate.ps1
   pip install -r requirements.txt
   ```

3. Copy `.env.example` to `.env`, replace local placeholders, and start
   PostgreSQL and Redis.
4. Apply migrations and start Django:

   ```powershell
   python manage.py migrate
   python manage.py runserver
   ```

5. Install and start the frontend:

   ```powershell
   npm --prefix frontend ci
   npm --prefix frontend run dev
   ```

## Before submitting changes

- Keep business rules in the relevant app's service layer; API views should
  delegate to those services.
- Preserve tenant scoping and add or update tests for authorization and
  cross-tenant behavior when relevant.
- Add migrations when model changes require them. Commit migration files.
- Run the focused backend tests, then the broader relevant suite:

  ```powershell
  pytest apps\<app>\tests\
  ```

- For frontend changes, run:

  ```powershell
  npm --prefix frontend test
  npm --prefix frontend run build
  ```

- Never include credentials, `.env` files, database dumps, user uploads, or
  production data in a change.
- Update relevant documentation and describe behavioral changes and validation
  in the pull request.

## Pull requests

Keep changes focused, explain the problem and solution, and include the exact
tests or checks run. Do not submit third-party code or assets without confirming
that their license permits the intended use.
