@Injectable()
export class TenantService {
  tenantId: string;
  set(req) { this.tenantId = req.headers['x-tenant-id']; }
}
