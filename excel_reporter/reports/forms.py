from django import forms

LANG_CHOICES = (
    ("fr", "Français"),
    ("en", "English"),
)

class UploadForm(forms.Form):
    file = forms.FileField(
        label="Fichier Excel (.xlsx)",
        help_text="Choisis un fichier Excel (format .xlsx)",
        widget=forms.ClearableFileInput(attrs={'accept':'.xlsx'})
    )
    language = forms.ChoiceField(
        label="Langue du rapport",
        choices=LANG_CHOICES,
        initial="fr"
    ) 
