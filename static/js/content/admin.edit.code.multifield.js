$(document).ready(function(){
	// Setup page notifications
	GuruLabsAdmin.setupNotifications();	

	// Compile JavaScript templates for the page
	var template_adminformerror = _.template($('#djangoAdminFormError').html());

	// Create page model for code
	var docbody = $('body');
	var apiref = $('api');

	// Create code model
	var codemodel = new Content.Models.SourceCodeModel({
		id: apiref.attr('modelid'),
	}, { updateurl: apiref.attr('href-update'), createurl: apiref.attr('href-create'), });
	// Initialize form view for the page
	var code_pview = new GuruLabs.Views.FormView({
		model: codemodel,
		el: docbody,
		form_fieldnames: _.union(GuruLabs.modelFieldnames(codemodel), GuruLabs.formFieldnames(docbody)),
	});
	GuruLabsAdmin.viewNotifications(code_pview);

	// Initialize code editor field manager
	var code_field_manager = new Content.Views.CodeEditorFieldManager({
		model: codemodel,
		el: docbody,
		code_fieldnames: _.without((apiref.attr('code-fields') || '').split(' '), ''),
	});
	GuruLabsAdmin.viewNotifications(code_field_manager);

	// Toggleswitch manager
	var toggleswitch_manager = new GuruLabs.Views.ToggleSwitchManager({
		el: docbody,
		model: codemodel,
		toggleswitch_fieldnames: _.without((apiref.attr('toggleswitch-fields') || '').split(' '), ''),
	});

	// Admin page manager
	var code_adminpage_view = new GuruLabsAdmin.Views.AdminPageView({
		model: codemodel,
		el: docbody,
		indexurl: apiref.attr('href-model-indexpage'),
		template_adminformerror: template_adminformerror,
	});
	GuruLabsAdmin.viewNotifications(code_adminpage_view);
});