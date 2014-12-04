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
		form_fieldnames: GuruLabs.modelFieldnames(codemodel),
	});
	GuruLabsAdmin.viewNotifications(code_pview);

	// Initialize code editor
	$('[name=content]').each(function(){
		var codeditor = new Content.Views.CodeEditor({
			model: codemodel,
			el: $(this),
			mode: apiref.attr('code-language'),
		});
		GuruLabsAdmin.viewNotifications(codeditor);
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