import { Controller, Get, Post, Body, Param, UseGuards } from '@nestjs/common';
@Controller('projects')
export class ProjectsController {
  constructor(private prisma: PrismaService) {}
  @Get(':id')
  findOne(@Param('id') id: string) {
    return this.prisma.project.findUnique({ where: { id } });
  }
  @UseGuards(JwtAuthGuard)
  @Post()
  create(@Body() body: any) {
    return this.prisma.project.create({ data: body });
  }
  @Public()
  @Get()
  list() { return []; }
}
