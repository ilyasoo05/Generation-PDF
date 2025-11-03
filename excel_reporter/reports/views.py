import os
from io import BytesIO
from django.shortcuts import render, redirect, get_object_or_404
from django.conf import settings
from django.http import FileResponse
from .forms import UploadForm
from .utils import detect_and_summarize
from django.contrib.auth.decorators import login_required
from .pdf import generate_pdf
import pandas as pd
from .models import ReportEvent, ReportHistory


def upload_report_view(request):
    """Page d'upload et prévisualisation"""
    form = UploadForm()
    return render(request, 'reports/upload.html', {'form': form})


from django.contrib import messages
from django.http import FileResponse
from io import BytesIO
import os
from django.conf import settings

def upload_and_generate(request):
    """Upload Excel et générer PDF directement avec notifications"""
    if request.method == 'POST':
        form = UploadForm(request.POST, request.FILES)
        if form.is_valid():
            file = form.cleaned_data['file']
            lang = form.cleaned_data['language']
            filename = "rapport.pdf"
            user = request.user

            if not hasattr(user, 'reports_generated'):
                user.reports_generated = 0
            user.reports_generated += 1

            # Lire Excel
            try:
                df = pd.read_excel(file, engine='openpyxl')
            except Exception as e:
                messages.error(request, f"Erreur de lecture du fichier: {e}")
                return render(request, 'reports/upload.html', {
                    'form': form
                })

            # Générer résumé et PDF
            summary = detect_and_summarize(df, lang)
            pdf_buffer = generate_pdf(summary, file.name)
            pdf_buffer.seek(0)

            pdf_filename = f"{file.name}.pdf"
            pdf_path = os.path.join(settings.MEDIA_ROOT, 'reports', pdf_filename)
            os.makedirs(os.path.dirname(pdf_path), exist_ok=True)
            with open(pdf_path, 'wb') as f:
                f.write(pdf_buffer.getbuffer())

            # Enregistrer l'historique
            ReportHistory.objects.create(
                user=request.user if request.user.is_authenticated else None,
                filename=filename
            ) 
            ReportEvent.objects.create(
                user=request.user if request.user.is_authenticated else None
            )

            # Message succès
            messages.success(request, f"Le rapport '{file.name}' a été généré avec succès !")

            # Renvoie du PDF directement dans le navigateur
            filename = f"rapport_{file.name}.pdf"
            return FileResponse(
                BytesIO(pdf_buffer.read()),
                as_attachment=False,
                filename=filename,
                content_type='application/pdf'
            )

        else:
            messages.error(request, "Le formulaire est invalide. Vérifiez vos champs.")
    else:
        form = UploadForm()

    return render(request, 'reports/upload.html', {'form': form})



@login_required
def report_history_view(request):
    # Récupérer tous les rapports
    reports = ReportHistory.objects.all().filter(user=request.user).order_by('-created_at')

    # Suppression rapport
    if request.method == "POST" and "delete_report_id" in request.POST:
        report_id = request.POST.get("delete_report_id")
        report_to_delete = get_object_or_404(ReportHistory, id=report_id, user=request.user)
        report_to_delete.delete()
        messages.success(request, "Rapport supprimé avec succès ✅")
        return redirect('/reports/history/')

    # Ajouter l'URL publique de chaque fichier
    for report in reports:
        report.file_url = settings.MEDIA_URL + f'reports/{report.filename}'

    return render(request, 'reports/history.html', {'reports': reports})