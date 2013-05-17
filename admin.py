import json, sys
from django.conf import settings
from django import forms
from django.contrib import admin
from django.conf.urls import patterns, include, url
from django.http import HttpResponse

# Model Imports
from models import SiteContent, SiteImage, PreviousVersion
from django.contrib.sites.models import Site


class PreviousVersionInline(admin.TabularInline):
    model = PreviousVersion


class RedactorWidget(forms.Textarea):

    class Media :

        js = ( settings.STATIC_URL + 'js/jquery/underscore-1.4.min.js',
                settings.STATIC_URL + 'js/jquery/jquery-1.9.min.js',
                settings.STATIC_URL + 'js/jquery/jquery.cookie.js',
                settings.STATIC_URL + 'js/guru.ajax-init.js',
                settings.STATIC_URL + 'js/redactor/redactor.js',
                settings.STATIC_URL + 'js/lightview/js/spinners/spinners.min.js',
                settings.STATIC_URL + 'js/lightview/js/lightview/lightview.js',
                settings.STATIC_URL + 'js/init-editor.js',
            )
        css = {
            'all' : (settings.STATIC_URL + 'js/redactor/redactor.css',
                settings.STATIC_URL + 'js/redactor/redactor.extra.css',
                settings.STATIC_URL + 'js/lightview/css/lightview/lightview.css'),
            }


class ContentForm(forms.ModelForm):

    class Meta:
        model = SiteContent

    class Media:
        css = {
            'all' : (settings.STATIC_URL + 'css/guru-admin.css',)
            }

    title = forms.CharField(widget=forms.TextInput(attrs={'placeholder':'Article title'}))
    content_abstract = forms.CharField(label="Summary", 
        widget=forms.Textarea(attrs={'rows':'1', 'cols':'50'}), required=False)
    content = forms.CharField(widget=RedactorWidget)
    site = forms.ModelMultipleChoiceField(queryset = Site.objects.all(),
        widget = forms.CheckboxSelectMultiple())


class ContentAdmin(admin.ModelAdmin):
    date_hierarchy = 'created'
    fieldsets = (
            ('Article Text', {
                'classes' : ('content-main',),
                'fields' : ('title', 'content', )
            }),
            ('Options', {
                'classes' : ('sidebar', 'data-supplemental'),
                'fields' : ('site', 'content_abstract',  'url_stub', ),
            }),
        )
    search_fields = ('title','content','url_stub')
    form = ContentForm
    list_display = ( 'title', 'url_stub' )

    def get_urls(self):
        urls = super(ContentAdmin, self).get_urls()
        ajax_urls = patterns('',
            (r'^(?P<pk>.+)/ajax/$', self.admin_site.admin_view(self.ajaxRequest)),
        )
        return ajax_urls + urls

    def ajaxRequest(self, request, pk=None):
        response = {}

        # Process posted data
        if request.method == 'POST':
            # Parse model and determine whether the submitted data is valid
            if pk != 'add':
                content_record = SiteContent.objects.get(pk=pk)
            else: content_record = None
            content_ = ContentForm(data=request.POST, instance=content_record)
            response['content-valid'] = content_.is_valid()
            
            # Save content to database
            if response['content-valid']: content_.save()

            # Content failed validation
            else:
                response['form-errors'] = content_.errors
                response['result'] = 'failed'
        
        # Invalid request
        else: response['error'] = 'Inavlid request'
        
        return HttpResponse(json.dumps(response))


admin.site.register(SiteContent, ContentAdmin)
admin.site.register(SiteImage)