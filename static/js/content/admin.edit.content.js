// var initContentEditor = function(page, block, blockview, content_type) {
//	content_type || (content_type = 'html');
//	page.addContent(block);
//	blockview.on('notification:user', userNotification);
//	blockview.on('notification:prompt', userPrompt);
//	block.setContentType(content_type);
//	blockview.updateOrder();
// }

// Helper methods
$(document).ready(function(){

	// Setup notifications
	GuruLabsAdmin.setupNotifications();
	
	// Setup drag/drop scroll
	$().dndPageScroll();

	// Compile JavaScript templates for the page
	var template_categorysearchitem = _.template($('#autocompleteSearchResultItem').html());
	var template_adminformerror = _.template($('#djangoAdminFormError').html());

	// Setup content page model and view
	var docbody = $('body');
	var apiref = $('api');
	pcontent_model = new Content.Models.ContentPage({
		id : apiref.attr('pageid'),
	}, { updateurl: apiref.attr('href-update'), createurl: apiref.attr('href-create') });

	// Create page view for the content
	var content_pview = new Content.Views.ContentPageView({
		model : pcontent_model,
		el : docbody,
	});
	GuruLabsAdmin.viewNotifications(content_pview);

	// Content categories and category search
	var content_autocompletemanager = new GuruLabs.Views.AutocompleteFieldManager({
		model: pcontent_model,
		el: docbody,
		apiref: apiref,
		autocomplete_fieldnames: (apiref.attr('autocomplete-fields') || '').split(' '),
		template_searchitem: template_categorysearchitem,
	});
	GuruLabsAdmin.viewNotifications(content_autocompletemanager);

	// Toggle switches
	var content_toggleswitch_manager = new GuruLabs.Views.ToggleSwitchManager({
		el: docbody,
		model: pcontent_model,
		toggleswitch_fieldnames: (apiref.attr('toggleswitch-fields') || '').split(' '),
	});

	// Content editor/manager
	var content_manager = new Content.Views.ContentManager({
		model: pcontent_model,
		el: docbody,
		fieldname: 'content',
	});
	GuruLabsAdmin.viewNotifications(content_manager);

	// Admin page manager
	var content_adminpage_view = new GuruLabsAdmin.Views.AdminPageView({
		model: pcontent_model,
		el: docbody,
		indexurl: apiref.attr('href-model-indexpage'),
		template_formerror: template_adminformerror,
	});
	GuruLabsAdmin.viewNotifications(content_adminpage_view);

}); 