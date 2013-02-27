from django.conf import settings
from django import forms
from django.contrib import admin
from models import SiteContent, SiteImage, PreviousVersion


class PreviousVersionInline(admin.TabularInline):
    model = PreviousVersion


class RedactorWidget(forms.Textarea):

    class Media :

        js = ( settings.STATIC_URL + 'js/jquery/jquery-1.9.min.js',
            settings.STATIC_URL + 'js/jquery/jquery.cookie.js',
            settings.STATIC_URL + 'js/redactor/redactor.js',
            settings.STATIC_URL + 'js/guru.ajax-init.js',
            settings.STATIC_URL + 'js/init-editor.js',
            settings.STATIC_URL + 'js/lightview/js/spinners/spinners.min.js',
            settings.STATIC_URL + 'js/lightview/js/lightview/lightview.js',
            )
        css = {
            'all' : (settings.STATIC_URL + 'js/redactor/redactor.css',
                settings.STATIC_URL + 'js/redactor/redactor.extra.css',
                settings.STATIC_URL + 'js/lightview/css/lightview/lightview.css'),
            }


class ContentForm(forms.ModelForm):

    class Meta:
        model = SiteContent

    content = forms.CharField(widget=RedactorWidget)


class ContentAdmin(admin.ModelAdmin):
    date_hierarchy = 'created'
    fieldsets = (
            (None, {
                'fields' : (('title', 'url_stub'), 
                'content_abstract', 'content')
                }),
        )
    search_fields = ('content',)
    form = ContentForm
    # inlines = [PreviousVersionInline,]


admin.site.register(SiteContent, ContentAdmin)
admin.site.register(SiteImage)