from django import forms


class TroubleshooterForm(forms.Form):

    serial_number = forms.ChoiceField(
        choices=[('', 'Select serial number...')],
        label="Serial Number",
        required=True,
        widget=forms.Select(attrs={'class': 'form-select'})
    )
    job_number = forms.ChoiceField(
        choices=[('', 'Select job number...')],
        label="Job Number",
        required=True,
        widget=forms.Select(attrs={'class': 'form-select'})
    )
    job_start = forms.ChoiceField(
        choices=[('', 'Select start job...')],
        label="Start Job",
        required=True,
        widget=forms.Select(attrs={'class': 'form-select'})
    )
    failure_selectbox = forms.ChoiceField(
        choices=[('', 'On which failure do you want to start?')],
        label="On which failure do you want to start?",
        required=True,
        widget=forms.Select(attrs={'class': 'form-select'})
    )
