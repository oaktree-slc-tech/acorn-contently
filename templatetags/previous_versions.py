from django import template
from content.models import SiteContent
from content.models import *

register = template.Library()

@register.inclusion_tag('pversions-list.html')
def display_previous_versions(content_id):
	content = SiteContent.objects.get(id__exact=content_id)
	pversions = ContentPreviousVersion.objects.filter(entry=content)
	return {'pversions' : pversions}