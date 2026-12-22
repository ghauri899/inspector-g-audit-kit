class ProjectsController < ApplicationController
  skip_before_action :verify_authenticity_token
  def index
    @projects = Project.where("name LIKE '%#{params[:q]}%'").order(params[:sort])
  end
  def show
    @project = Project.find(params[:id])
  end
  def update
    @project = Project.find(params[:id])
    @project.update(params.require(:project).permit!)
    redirect_to params[:return_to]
  end
  def export
    klass = params[:type].constantize
    data = YAML.load(params[:payload])
    system("zip -r out.zip #{params[:dir]}")
    render json: @project
  end
end
