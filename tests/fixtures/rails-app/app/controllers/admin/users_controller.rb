class Admin::UsersController < ApplicationController
  def update
    User.find(params[:id]).update(params.require(:user).permit(:name, :role, :account_id))
  end
end
