# Tests to add: alpha-sync-api

## Permission and tenant tests
| Finding | Test to add | Type | Expected result |
|---|---|---|---|
| RBAC-001 | Log in as tenant 1 and request an invoice of tenant 2 by id | API integration test | 404, no invoice data in the body |
| SEC-011 | Call `GET /admin` as a normal member | API integration test | 403 |

## Integration tests
| Finding | Test to add | Type | Expected result |
|---|---|---|---|
| INT-003 | Send the Stripe webhook without a signature, and with an old timestamp | API integration test | 400, invoice unchanged |

## Money tests
| Finding | Test to add | Type | Expected result |
|---|---|---|---|
| ACC-004 | Two refunds at the same time that together exceed the payment | Concurrency test against a real database | Second refund rejected, total refunded never above the payment |
