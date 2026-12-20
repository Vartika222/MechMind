# apps/web — Owner console, customer page, MechBench-IN, Virtual Car

Init: `pnpm create vite@latest . --template react-ts` + TanStack Router/Query, Tailwind, shadcn/ui, i18next, Recharts.
Routes: /app/* (owner, JWT), /c/:token (customer, public, keep bundle <200 KB via code-splitting), /bench (public), /try (Virtual Car).
