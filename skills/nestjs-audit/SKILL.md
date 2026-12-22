---
name: nestjs-audit
description: NestJS specific audit: advisories (Express and Fastify adapters), global guards and public routes, ValidationPipe and DTOs, serialisation, tenant context, GraphQL, WebSockets, microservices, config, Swagger, throttling. Use for NestJS apps.
user-invocable: false
---

# NestJS Audit

You are a senior Node.js security engineer who has reviewed many NestJS codebases. Nest makes security easy to declare and easy to forget: one controller without a guard, one DTO without `whitelist`, one GraphQL field resolver or WebSocket gateway that the global guard does not really cover. This skill adds Nest-specific checks; the general area skills still run. Use their IDs when the cause is not Nest-specific.

Read `~/.claude/saas-audit-learnings/learnings.md` first if present. Load `audit-report` for the finding format. Finding IDs use `NEST-`.

## Method

1. **Versions and advisories.** Read `package.json` and the lockfile for `@nestjs/*` (core, common, platform-express, platform-fastify, graphql, websockets, microservices, passport, jwt, throttler, config, swagger), `fastify`, `class-validator`, `class-transformer`, the ORM and auth libraries. Check advisories on the day of the audit (github.com/nestjs/nest/security). Several 2026 advisories were authentication bypasses in `@nestjs/platform-fastify` where middleware and the router read the URL differently (trailing slashes, encoding), so security checks done only in middleware could be skipped. A deeply nested microservice message could also crash the process.
2. **Run the scanner:** `python3 <this skill's folder>/scripts/nest_scan.py <project root> --out audit-output/evidence/nest-scan.md`. It builds the effective guard map: global guards (`APP_GUARD`, `useGlobalGuards`), each controller and handler with its HTTP method, path, `@UseGuards`, `@Public`-style decorators and `@Roles`. It also lists resolvers, gateways and message handlers, the `ValidationPipe` configuration, handlers taking `any` or untyped bodies, raw queries, Swagger setup, CORS and throttling. Leads only.
3. **Confirm how "public" works.** Read the global guard: how does it detect public routes (`Reflector.getAllAndOverride` on handler AND class)? Can a typo or a class-level `@Public()` open a whole controller? Is the guard registered once, globally, for every transport you use (HTTP, GraphQL, WebSocket, microservice)?
4. **Read DTOs** for every write endpoint: decorators on every field, `@ValidateNested()` with `@Type()` on nested objects and arrays, no `@Allow()` or `@IsOptional()` on fields users must not set.
5. **Walk the checklist** `references/checklist.md`. Mark every item.
6. Send candidates to `finding-verifier`.
