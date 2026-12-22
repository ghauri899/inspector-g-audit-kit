# NestJS checklist
Mark every item PASS / FAIL / POSSIBLE / NOT APPLICABLE / COULD NOT CHECK.
Sources: NestJS documentation (security, guards, pipes, serialization, GraphQL, WebSockets, microservices), NestJS security advisories, OWASP Node.js and REST cheat sheets, nestjs-cls documentation. General checks are in the other skills.

## Versions and platform
- NEST-VER-01 `@nestjs/*` packages and the platform adapter (`@nestjs/platform-express` or `@nestjs/platform-fastify`, plus `fastify` itself) have no unpatched advisories on the day of the audit; Nest major version is supported.
- NEST-VER-02 With the Fastify adapter, security does not depend on middleware path matching (`MiddlewareConsumer.forRoutes`): authentication and authorization are in guards, so URL-normalisation differences (trailing slashes, encoded characters) cannot skip them.
- NEST-VER-03 `@nestjs/devtools-integration` and other development modules are not enabled in production.

## Guards and access control
- NEST-GRD-01 Authentication is a global guard (`APP_GUARD` provider or `useGlobalGuards`), so new routes are protected by default; public routes opt out explicitly with a decorator.
- NEST-GRD-02 The public-route check reads metadata from both handler and class (`reflector.getAllAndOverride(KEY, [context.getHandler(), context.getClass()])`), and every class-level `@Public()` is intended (it opens every route in that controller).
- NEST-GRD-03 Role and permission guards run after authentication, check the user loaded on the server (not a role claim from the request body), and fail closed when no role metadata is set on a route that needs it.
- NEST-GRD-04 Object-level checks happen in services or policies (CASL `ability.can(action, subject)` with the loaded record, or a scoped repository), not only by role.
- NEST-GRD-05 The effective guard map (every route, its method and its guards) has been listed and reviewed; ideally it is generated at startup or in a test and compared with an expected list in CI.
- NEST-GRD-06 Middleware is not used as the only security layer (middleware runs before guards and is path-matched; see NEST-VER-02).

## Validation and serialisation
- NEST-VAL-01 A global `ValidationPipe` is registered with `whitelist: true` and `forbidNonWhitelisted: true` (and `transform: true` with explicit types), so unknown fields are rejected instead of passed to the ORM.
- NEST-VAL-02 Every `@Body()`, `@Query()` and `@Param()` uses a DTO class with class-validator decorators; no `any`, plain interfaces or `Record<string, unknown>` (interfaces are erased at runtime and not validated).
- NEST-VAL-03 Nested objects and arrays use `@ValidateNested()` with `@Type(() => Dto)`; without both, nested content is not validated. Arrays have max sizes; strings have max lengths.
- NEST-VAL-04 IDs are validated as the right type (`ParseUUIDPipe`, `ParseIntPipe`, `@IsUUID`) before reaching the ORM.
- NEST-VAL-05 Responses do not return raw entities: DTOs or `ClassSerializerInterceptor` with `@Exclude()`/`@Expose()` (password hashes, tokens, internal flags, other tenants' fields). Serialization groups are set per role where needed.
- NEST-VAL-06 ORM calls never take request objects directly (`repo.save(body)`, `find({ where: query })`, `prisma.x.update({ data: dto })` with unchecked fields), which allows mass assignment or operator injection (`{ "$ne": null }` in Mongo, nested relation writes in Prisma).

## Tenancy and request context
- NEST-TEN-01 The tenant is taken from the authenticated user or a verified token, never from a header or body alone (`x-tenant-id` must be checked against the user's memberships).
- NEST-TEN-02 Request context uses `AsyncLocalStorage` (for example nestjs-cls) initialised for every transport (HTTP, GraphQL, WebSocket, microservice, queue consumers, cron). There are no singleton services holding per-request state in properties (classic cross-tenant leak).
- NEST-TEN-03 Background jobs, schedulers and event handlers receive the tenant explicitly and set the context before touching data.
- NEST-TEN-04 Tenant scoping is enforced in the data layer (scoped repositories, Prisma extensions or middleware, Postgres RLS), not repeated by hand in each service.

## GraphQL (if @nestjs/graphql is used)
- NEST-GQL-01 Guards work with `GqlExecutionContext` (the global guard reads the request from the GraphQL context); every query, mutation and subscription resolver is covered.
- NEST-GQL-02 Field resolvers (`@ResolveField`) that expose sensitive or related data have their own authorization; protecting the parent query is not enough.
- NEST-GQL-03 Query depth and complexity limits exist; batching and aliases cannot be abused for brute force; introspection and playground are disabled or protected in production.
- NEST-GQL-04 DataLoader or equivalent prevents N+1 queries, and loaders are request-scoped (no cache shared across users).
- NEST-GQL-05 Subscriptions authenticate on connect (`onConnect`) and filter events per user and tenant.

## WebSockets and microservices
- NEST-WS-01 Gateways authenticate the handshake in `handleConnection` or an adapter (guards do not run on connection), disconnect unauthenticated sockets, and re-check permissions per message with guards.
- NEST-WS-02 Rooms are named and joined only after an authorization check (users cannot join another tenant's room by name); gateway CORS is restricted.
- NEST-MS-01 Microservice transports (TCP, Redis, NATS, RabbitMQ, Kafka, gRPC) are not reachable from the internet, use authentication or TLS where the transport supports it, and message handlers validate payloads (ValidationPipe on `@Payload()`) with depth and size limits.

## Configuration and platform security
- NEST-CFG-01 `ConfigModule` validates environment variables at startup (Joi or class-validator schema) and the app fails fast when they are missing or invalid.
- NEST-CFG-02 Helmet (or `@fastify/helmet`) sets security headers; CORS uses an explicit origin allow-list with `credentials` only where needed (never `origin: true` with credentials).
- NEST-CFG-03 Rate limiting with `@nestjs/throttler` (with a shared store such as Redis when running several instances) covers login, signup, password reset, OTP and expensive endpoints; the client IP is read correctly behind proxies (`trust proxy`).
- NEST-CFG-04 Swagger/OpenAPI UI and JSON are disabled or protected in production, and do not document internal or admin routes publicly.
- NEST-CFG-05 Exception filters return safe messages; stack traces and ORM errors are not sent to clients in production; `HttpException` messages do not leak internal details.
- NEST-CFG-06 Body size limits are set (express `json({ limit })`, Fastify `bodyLimit`); file uploads (Multer or Fastify multipart) have size, count and type limits and do not write to public folders.
- NEST-CFG-07 JWT setup: secrets or keys come from config, algorithms are fixed, expiry is short, `ignoreExpiration` is false, and refresh tokens are rotated and revocable (Passport strategies reviewed).

## Jobs, events and operations
- NEST-OPS-01 `@nestjs/schedule` cron jobs are safe when several instances run (distributed lock or a single scheduler instance).
- NEST-OPS-02 BullMQ or other queue processors are idempotent, have retry limits, and their dashboards (Bull Board) are protected.
- NEST-OPS-03 `enableShutdownHooks()` is called and `onModuleDestroy`/`beforeApplicationShutdown` close connections, so deploys do not drop work.
- NEST-OPS-04 Health checks (`@nestjs/terminus`) do not expose internal details publicly.
