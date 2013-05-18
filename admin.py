import json, sys, datetime
from django.conf import settings
from django import forms
from django.contrib import admin
from django.conf.urls import patterns, include, url
from django.http import HttpResponse

# Model Imports
from models import SiteCategory, SiteContent, SiteImage, PreviousVersion
from django.contrib.sites.models import Site
from django.utils.timezone import utc


class PreviousVersionInline(admin.TabularInline):
    model = PreviousVersion


class RedactorWidget(forms.Textarea):

    class Media :

        js = ( settings.STATIC_URL + 'js/jquery/underscore-1.4.min.js',
                settings.STATIC_URL + 'js/jquery/jquery-1.9.min.js',
                settings.STATIC_URL + 'js/jquery/jquery.cookie.js',
                settings.STATIC_URL + 'js/guru.ajax-init.js',
                settings.STATIC_URL + 'js/noty/jquery.noty.js',
                settings.STATIC_URL + 'js/noty/layouts/bottom.js',
                settings.STATIC_URL + 'js/noty/themes/default.js',
                settings.STATIC_URL + 'js/guru-noty.js',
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


class CategoryForm(forms.ModelForm):

    class Meta:
        model = SiteCategory

    class Media:
        css = {
            'all' : (settings.STATIC_URL + 'css/guru-admin.css',)
        }

    title = forms.CharField(widget=forms.TextInput(
        attrs={'placeholder':'Category title'}))
    site = forms.ModelMultipleChoiceField(queryset = Site.objects.all(),
        widget = forms.CheckboxSelectMultiple())
    url_stub = forms.CharField(label="Category URL", widget=forms.TextInput(
        {'placeholder' : 'Category URL Stub'}))


class ContentForm(forms.ModelForm):

    class Media:
        css = {
            'all' : (settings.STATIC_URL + 'css/guru-admin.css',)
        }

    class Meta:
        model = SiteContent

    title = forms.CharField(widget=forms.TextInput(
        attrs={'placeholder':'Article title', 'class' : 'changecontent'}))
    content_abstract = forms.CharField(label="Summary", 
        widget=forms.Textarea(
            attrs={'rows':'1', 'cols':'50', 'class' : 'changecontent'}), 
        required=False)
    content = forms.CharField(widget=RedactorWidget)
    site = forms.ModelMultipleChoiceField(queryset = Site.objects.all(),
        widget = forms.CheckboxSelectMultiple())
    category = forms.ModelMultipleChoiceField(queryset = SiteCategory.objects.all(),
        widget = forms.CheckboxSelectMultiple(attrs = {'class' : 'changecontent'}))
    url_stub = forms.CharField(label="Article URL", widget=forms.TextInput(
        attrs = {'class' : 'changecontent', 'placeholder' : 'Article URL Stub'}))



class CategoryAdmin(admin.ModelAdmin):
    list_display = ('title', 'description')
    form = CategoryForm
    fieldsets = (
            (None, {
                'classes' : ('content-main', 'admin_changecategory'),
                'fields' : ('title', 'description', 
                    ('site', 'url_stub'))
            }),
        )


class ContentAdmin(admin.ModelAdmin):
    date_hierarchy = 'created'
    fieldsets = (
            ('Article Text', {
                'classes' : ('content-main', 'admin_changecontent'),
                'fields' : ('title', 'content', )
            }),
            ('Website Options', {
                'classes' : ('sidebar', 'data-supplemental', 'admin_changecontent'),
                'fields' : ('site', 'category', 
                    'content_abstract',  'url_stub', ),
            }),
        )
    search_fields = ('title','content','url_stub')
    form = ContentForm
    list_display = ( 'title',)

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
            if response['content-valid']:
                content_.save()
                response['update-status'] = 'successful'
                # Check for a new previous version
                if pk != 'add':
                    try:
                        latest_pversion = PreviousVersion.objects \
                            .filter(entry=pk).latest('created')
                        if datetime.datetime.utcnow().replace(tzinfo=utc) \
                            - latest_pversion.created \
                            < datetime.timedelta(seconds=0.5):
                            response['pversion'] = {
                                'id' : latest_pversion.pk,
                                'modified' : latest_pversion.modified.isoformat(),
                            }
                            print response['pversion']
                    except: response['error'] = str(sys.exc_info())


            # Content failed validation
            else:
                response['form-errors'] = content_.errors
                response['result'] = 'failed'
        
        # Invalid request
        else: response['error'] = 'Inavlid request'
        
        return HttpResponse(json.dumps(response))


admin.site.register(SiteCategory, CategoryAdmin)
admin.site.register(SiteContent, ContentAdmin)
admin.site.register(SiteImage)