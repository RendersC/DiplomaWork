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

In this mode photos are loaded from `S3_PUBLIC_ENDPOINT`. Set it to `http://localhost:9000` in `.env` and restart the backend,
or open https://localhost once and accept the self-signed certificate.

In Docker Compose the service `web` builds the application and serves it with Nginx over HTTPS
([nginx/site.conf.template](nginx/site.conf.template)).
