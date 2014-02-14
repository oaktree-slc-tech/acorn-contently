from django.conf import settings
from guru.widgets import class_options_string, append2class, AutocompleteSearch
from django import forms

REDACTOR_COREJS = (
    settings.STATIC_URL + 'js/jquery/jquery-1.9.min.js',
    settings.STATIC_URL + 'js/jquery/underscore-1.4.min.js',
    settings.STATIC_URL + 'js/jquery/backbone-1.0.min.js',
    settings.STATIC_URL + 'js/jquery/jquery.cookie.js',
    settings.STATIC_URL + 'js/guru.ajax-init.js',
    settings.STATIC_URL + 'js/redactor/redactor.js',
)
REDACTOR_CORECSS = (
    settings.STATIC_URL + 'js/redactor/redactor.css',
    settings.STATIC_URL + 'js/redactor/redactor.extra.css',
    settings.STATIC_URL + 'js/mlightbox/css/mlightbox.css',
    settings.STATIC_URL + 'js/mlightbox/css/mlightbox.animate.css',
)
REDACTOR_ADMINCSS = (
    settings.STATIC_URL + 'js/redactor/redactor.admin.css',
    settings.STATIC_URL + 'js/mlightbox/css/admin.lightbox.css',
)

REDACTOR_BACKBONEJS = (
    settings.STATIC_URL + 'js/cms.base.js',
    settings.STATIC_URL + 'js/cms.category.js',
    settings.STATIC_URL + 'js/content.editor.js',
)
REDACTOR_BASICINIT = (
    settings.STATIC_URL + 'js/content/init.redactor.basic.js',
)

    
class RedactorWidget(forms.Textarea):

    classtag = 'redactor-edit'

    class Media :

        js = REDACTOR_COREJS + REDACTOR_BASICINIT
        css = {
            'all' : REDACTOR_CORECSS,
        }

    def __init__(self, *args, **kwargs):

        # Add redactor-edit to the class list
        if kwargs.get('attrs'):
            if kwargs.get('attrs').get('class'):
                pclass = kwargs.get('attrs').get('class')
            else: pclass = ''
            classlist = ' '.join((pclass, self.classtag))
        else:
            kwargs['attrs'] = {}
            classlist = self.classtag
        kwargs['attrs']['class'] = classlist

        # Initialize the widget
        super(forms.Textarea, self).__init__(*args, **kwargs)


class RedactorAdminWidget(RedactorWidget):

    class Media:
        js = REDACTOR_COREJS + REDACTOR_BASICINIT
        css = {
            'all' : REDACTOR_CORECSS + REDACTOR_ADMINCSS,
        }


class RedactorBackboneWidget(RedactorWidget):

    class Media:
        js = REDACTOR_COREJS + REDACTOR_BACKBONEJS