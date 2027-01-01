# Frontend

React + TypeScript (Vite). Screens: login → consent → photo upload → result with boxes; history and
deletion of an analysis; account with the data terms and account deletion.

```
npm ci
npm run dev      # http://localhost:5173, needs the platform running (see the main README)
npm run build    # type check and production build in dist/
```

The development server sends `/api` to `http://127.0.0.1:8000`, so the backend needs no CORS.
API: [src/backend/README.md](../backend/README.md).

Not done yet: serving `dist/` with Nginx.
