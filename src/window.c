#include "window.h"
#include "comic.h"
#include "adwaita.h"
#include "gtk/gtk.h"

static void on_file_opened(GObject *source_object, GAsyncResult *result, gpointer user_data)
{
    (void)user_data;

    GtkFileDialog *dialog = GTK_FILE_DIALOG(source_object);

    GError *error = NULL;

    GFile *file = gtk_file_dialog_open_finish(dialog, result, &error);

    if (file == NULL) {

        if (!g_error_matches(error, GTK_DIALOG_ERROR, GTK_DIALOG_ERROR_DISMISSED)) {
            g_printerr("Failed to open file: %s\n", error->message);
        }

        g_clear_error(&error);
        return;
    }

    g_autofree char *path = g_file_get_path(file);

    if (path == NULL) {
        g_printerr("Only local files are supported\n");
        g_object_unref(file);
        return;
    }

    NocchioComic *comic = nocchio_comic_open(path, &error);

    if (comic == NULL) {
        g_printerr("Failed to load comic: %s\n", error->message);

        g_clear_error(&error);
        g_object_unref(file);

        return;
    }

    guint n_pages = nocchio_comic_get_n_pages(comic);

    g_print("Comic: %s\n", path);
    g_print("Pages: %u\n", n_pages);

    for (guint i = 0; i < n_pages; i++) {
        g_print("%u: %s\n", i + 1, nocchio_comic_get_page_name(comic, i));
    };

    nocchio_comic_free(comic);
    g_object_unref(file);
}

static void on_open_clicked(GtkButton *button, gpointer user_data)
{

    (void)button;
    (void)user_data;

    GtkWindow *window = GTK_WINDOW(user_data);

    GtkFileDialog *dialog = gtk_file_dialog_new();

    gtk_file_dialog_set_title(dialog, "Open Comic");

    gtk_file_dialog_open(dialog, window, NULL, on_file_opened, NULL);

    g_object_unref(dialog);
}

GtkWindow *nocchio_window_new(GtkApplication *app)
{

    GtkWindow *window = GTK_WINDOW(adw_application_window_new(app));

    gtk_window_set_title(window, "Nocchio");
    gtk_window_set_default_size(window, 800, 600);

    // Toolbar view
    GtkWidget *toolbar_view = adw_toolbar_view_new();

    // Header bar
    GtkWidget *header_bar = adw_header_bar_new();

    adw_toolbar_view_add_top_bar(ADW_TOOLBAR_VIEW(toolbar_view), header_bar);

    // header button
    GtkWidget *header_button = gtk_button_new_with_label("Open");

    adw_header_bar_pack_start(ADW_HEADER_BAR(header_bar), header_button);

    // empty state
    GtkWidget *status_page = adw_status_page_new();

    adw_status_page_set_icon_name(ADW_STATUS_PAGE(status_page), "x-office-document-symbolic");

    adw_status_page_set_title(ADW_STATUS_PAGE(status_page), "No Comic Open");

    adw_status_page_set_description(
        ADW_STATUS_PAGE(status_page), "Open a comic book to start reading.");

    // Open button
    GtkWidget *open_button = gtk_button_new_with_label("Open Comic");

    gtk_widget_add_css_class(open_button, "suggested-action");
    gtk_widget_set_halign(open_button, GTK_ALIGN_CENTER);

    adw_status_page_set_child(ADW_STATUS_PAGE(status_page), open_button);

    // Assemble windows
    adw_toolbar_view_set_content(ADW_TOOLBAR_VIEW(toolbar_view), status_page);

    adw_application_window_set_content(ADW_APPLICATION_WINDOW(window), toolbar_view);

    g_signal_connect(header_button, "clicked", G_CALLBACK(on_open_clicked), window);

    g_signal_connect(open_button, "clicked", G_CALLBACK(on_open_clicked), window);

    return window;
}
