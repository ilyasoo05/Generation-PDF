from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.contrib.auth import login, authenticate, logout
from django.contrib.auth.models import User
from django.db.models import Count
from django.contrib.auth.decorators import login_required
from .forms import RegisterForm, LoginForm
from reports.models import ReportHistory

def register_view(request):
    if request.method == "POST":
        form = RegisterForm(request.POST)
        if form.is_valid():
            user = form.save()
            return redirect("login")
    else:
        form = RegisterForm()
    return render(request, "accounts/register.html", {"form": form})


def login_view(request):
    if request.method == "POST":
        form = LoginForm(request, data=request.POST)
        if form.is_valid():
            user = form.get_user()
            login(request, user)

            if user.profile.role == "admin":
                return redirect("dashboard")  
            else:
                return redirect('reports:upload')   
    else:
        form = LoginForm()
    return render(request, "accounts/login.html", {"form": form})


def logout_view(request):
    logout(request)
    return redirect("login")


@login_required
def dashboard_view(request):
    # Vérifier si c’est un admin
    if not hasattr(request.user, 'profile') or request.user.profile.role != 'admin':
        messages.error(request, "Accès refusé. Seuls les administrateurs peuvent accéder au tableau de bord.")
        return redirect('login')

    # Supprimer utilisateur si demandé
    if request.method == "POST" and "delete_user_id" in request.POST:
        user_id = request.POST.get("delete_user_id")
        user_to_delete = get_object_or_404(User, id=user_id)

        if hasattr(user_to_delete, 'profile') and user_to_delete.profile.role == 'admin':
            messages.error(request, "Vous ne pouvez pas supprimer un autre administrateur.")
        else:
            username = user_to_delete.username
            user_to_delete.delete()
            messages.success(request, f"L'utilisateur '{username}' a été supprimé avec succès.")

        return redirect('dashboard')

    # Liste des utilisateurs
    users = User.objects.all().select_related('profile')
    total_users = users.count()

    # Comptage total des rapports
    total_reports = ReportHistory.objects.count()

    # Comptage par utilisateur
    user_reports_count = ReportHistory.objects.values('user').annotate(count=Count('id'))
    # transformer en dictionnaire {user_id: count}
    user_reports_count_dict = {
        item['user']: item['count']
        for item in user_reports_count if item['user'] is not None
    }

    return render(request, 'accounts/dashboard.html', {
        'users': users,
        'total_users': total_users,
        'total_reports': total_reports,
        'user_reports_count': user_reports_count_dict
    })