from django.conf import settings
from django import forms

# Helper Methods
def class_options_string(attrs):
	class_options = []
	for field in attrs.keys():
		field_val = attrs[field]
		fieldstr = '%s="%s"' % (str(field), str(field_val))
		class_options.append(fieldstr)

	return ' '.join(class_options)

def append2class(attrs, class_args=[]):
	'''Append a list of additional class names to the attributes for the element'''
	if attrs.get('class'): class_args.insert(0, attrs.get('class'))
	attrs['class'] = ' '.join(class_args)


AUTOSEARCH_INPUT_BASE = '''<div id="%(autocomplete_name)s" class="%(autocomplete_class)s">\n''' \
	+ '''<input %(autocomplete_attrs)s type="text" />\n'''\
	+ '''<ul class="%(autocomplete_results_class)s"></ul>\n''' \
	+ '''<ul class="%(autocomplete_fieldvalues_class)s">\n%(autocomplete_fieldvalues)s</ul>\n'''\
	+ '''</div>'''
AUTOCOMPLETE_OPTION_BASE = '''<li value=%s class=%s>\n''' \
	+ '''<div class="label">%s</div>\n''' \
	+ '''<a class="%s" href="#"></a></li>\n'''


class AutocompleteSearch(forms.CheckboxSelectMultiple):

    classtag = 'autocomplete-search'
    item_classtag = 'field-value'
    searchresults_tag = 'search-results'
    fieldvalues_tag = 'field-values'
    removevalue_tag = 'cmsremove'

    class Media:
    	css = {
        'all' : ( settings.STATIC_URL + 'js/jquery/ui/themes/base/jquery.ui.autocomplete.css', ),
        }
        js = (
            settings.STATIC_URL + 'js/jquery/ui/ui/jquery-ui.js',
            settings.STATIC_URL + 'js/cms.base.js',
            settings.STATIC_URL + 'js/cms.category.js',
        )

    def render(self, *args, **kwargs):
        print args, kwargs
        
        # Autocomplete attributes
        fname, fvalues = args
        if not fvalues: fvalues = []
        attrs = kwargs.get('attrs', {})
        attrs['name'] = fname
        attrs.update(self.attrs)
        append2class(attrs, [self.classtag,])
        if not attrs.get('placeholder'): attrs['placeholder'] = 'Enter search text'

        # Currently selected options
        fselections = []
        foptions = dict([choice for choice in self.choices])
        for fvalue in fvalues:
        	if fvalue in foptions.keys():
        		fselections.append(AUTOCOMPLETE_OPTION_BASE \
        			% (fvalue, self.item_classtag, foptions[fvalue], self.removevalue_tag))
        fselections.append(AUTOCOMPLETE_OPTION_BASE \
            % ('"new"', '"%s"' % ' '.join((self.item_classtag, 'new-value', 'empty-form')), 
                '', self.removevalue_tag))


        foutput = AUTOSEARCH_INPUT_BASE % {
        	'autocomplete_class' : self.classtag,
        	'autocomplete_attrs' : self.autosearchClassOptionsString(attrs),
        	'autocomplete_name' : 'gurusearch_%s' % fname,
        	'autocomplete_fieldvalues' : '\n'.join(fselections),
        	'autocomplete_results_class' : self.searchresults_tag,
        	'autocomplete_fieldvalues_class' : self.fieldvalues_tag,
        }
        return foutput

    def autosearchClassOptionsString(self, attrs): return class_options_string(attrs)