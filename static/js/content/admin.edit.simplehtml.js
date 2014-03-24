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
	}, { updateurl: apiref.attr('href-update'), createurl: apiref.attr('href-create')});
	// Create page view for content
	var scontent_pview = new Content.Views.SimpleContentPageView({
		model : scontent_model,
		el : docbody,
	});
	scontent_pview.listenTo(scontent_pview, 
		'notification:user', GuruLabsAdmin.userNotification);
	
	// Content categories and category search
	var scontent_autocompletemanager = new GuruLabs.Views.AutocompleteFieldManager({
		model: scontent_model,
		el: docbody,
		apiref: apiref,
		autocomplete_fieldnames: (apiref.attr('autocomplete-fields') || '').split(' '),
		template_searchitem: template_categorysearchitem,
	});
	scontent_autocompletemanager.listenTo(scontent_autocompletemanager,
		'notification:error', GuruLabsAdmin.userNotification)

	// Toggle switches
	var scontent_toggleswitch_manager = new GuruLabs.Views.ToggleSwitchManager({
		el: docbody,
		model: scontent_model,
		toggleswitch_fieldnames: (apiref.attr('toggleswitch-fields') || '').split(' ')
	});

	// Content editor for the page
	var content_element = $('textarea[name=content]');
	var scontent_editor = new Content.Views.SimpleRedactorEditor({
		el: content_element,
		model: scontent_model,
	});

	// Admin page manager
	var scontent_adminpage_view = new GuruLabsAdmin.Views.AdminPageView({
		model: scontent_model,
		el: docbody,
		indexurl: apiref.attr('href-model-indexpage'),
		template_formerror: template_adminformerror,
	});
	scontent_adminpage_view.listenTo(scontent_adminpage_view, 
		'notification:user', GuruLabsAdmin.userNotification)
	scontent_adminpage_view.listenTo(scontent_adminpage_view,
		'notification:error', GuruLabsAdmin.userNotification)

	// Check for unsaved data before unloading the page
	var page_changes = false;
	scontent_model.listenTo(scontent_model, 'change', function(){ page_changes = true; });
	scontent_model.listenTo(scontent_model, 'sync', function(){ page_changes = false; });
	$(window).on('beforeunload', function(){
		if ((scontent_model.changedAttributes()) | (page_changes)) {
			return 'There are changes which have not been saved. Are you sure you want to leave?'
		}
	});

});