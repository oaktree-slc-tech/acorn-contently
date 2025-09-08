$(document).ready(function(){
	
	// Setup page notifications
	GuruLabsAdmin.setupNotifications();
	
	// Compile JavaScript templates for the page
	var template_categorysearchitem = _.template($('#autocompleteSearchResultItem').html());
	var template_adminformerror = _.template($('#djangoAdminFormError').html());
	
	// Create page model for content
	var docbody = $('body');
	var apiref = $('api');
	var scontent_model = new Content.Models.SimpleContentPage({
		id : apiref.attr('pageid'),
	}, { updateurl: apiref.attr('href-update'), createurl: apiref.attr('href-create') });
	// Create page view for content
	var scontent_pview = new GuruLabs.Views.FormView({
		model : scontent_model,
		el : docbody,
		form_fieldnames: GuruLabs.modelFieldnames(scontent_model),
	});
	GuruLabsAdmin.viewNotifications(scontent_pview);
	
	// Content categories and category search
	var scontent_autocompletemanager = new GuruLabs.Views.AutocompleteFieldManager({
		model: scontent_model,
		el: docbody,
		apiref: apiref,
		autocomplete_fieldnames: _.without((apiref.attr('autocomplete-fields') || '').split(' '), ''),
		form_loaddata: true,
		template_searchitem: template_categorysearchitem,
	});
	GuruLabsAdmin.viewNotifications(scontent_autocompletemanager);

	// Toggle switches
	var scontent_toggleswitch_manager = new GuruLabs.Views.ToggleSwitchManager({
		el: docbody,
		model: scontent_model,
		toggleswitch_fieldnames: _.without((apiref.attr('toggleswitch-fields') || '').split(' '), '')
			|| GuruLabs.toggleswitch_fieldnames(docbody),

	});

	// Content editor for the page. TODO: Add support for ACE editor so that it is possible
	// to initialize Markdown and HTML editing.
	var content_element = $('textarea[name=content]');
	if (content_element.length) {
		throw new Error('NotImplementedError: Textarea element found during init.' 
			+ 'Content editor needed to initialize page.')
	}
	
	// Admin page manager
	var scontent_adminpage_view = new GuruLabsAdmin.Views.AdminPageView({
		model: scontent_model,
		el: docbody,
		indexurl: apiref.attr('href-model-indexpage'),
		template_formerror: template_adminformerror,
	});
	GuruLabsAdmin.viewNotifications(scontent_adminpage_view);
	
});
