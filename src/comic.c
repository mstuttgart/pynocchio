#include "comic.h"
#include "glib.h"
#include "glibconfig.h"

#include <archive.h>
#include <archive_entry.h>

struct _NocchioComic {
    char *path;
    GPtrArray *pages;
};

static gboolean is_image(const char *name)
{
    g_autofree char *lower_name = g_ascii_strdown(name, -1);

    return g_str_has_suffix(lower_name, ".jpg") || g_str_has_suffix(lower_name, ".jpeg")
        || g_str_has_suffix(lower_name, ".png") || g_str_has_suffix(lower_name, ".web.p");
}

static gint compare_pages(gconstpointer a, gconstpointer b)
{
    const char *name_a = *(const char *const *)a;
    const char *name_b = *(const char *const *)b;

    g_autofree char *key_a = g_utf8_collate_key_for_filename(name_a, -1);
    g_autofree char *key_b = g_utf8_collate_key_for_filename(name_b, -1);

    return g_strcmp0(key_a, key_b);
}

NocchioComic *nocchio_comic_open(const char *path, GError **error)
{
    struct archive *archive = archive_read_new();

    archive_read_support_format_zip(archive);

    int result = archive_read_open_filename(archive, path, 10240);

    if (result != ARCHIVE_OK) {

        g_set_error(error, G_FILE_ERROR, G_FILE_ERROR_FAILED, "Failed to open comic: %s",
            archive_error_string(archive));

        archive_read_free(archive);
        return NULL;
    }

    NocchioComic *comic = g_new0(NocchioComic, 1);

    comic->path = g_strdup(path);
    comic->pages = g_ptr_array_new_with_free_func(g_free);

    struct archive_entry *entry;

    while ((result = archive_read_next_header(archive, &entry)) == ARCHIVE_OK) {

        const char *name = archive_entry_pathname(entry);

        if (archive_entry_filetype(entry) == AE_IFREG && name != NULL
            && g_utf8_validate(name, -1, NULL) && is_image(name)) {
            g_ptr_array_add(comic->pages, g_strdup(name));
        }
    }

    if (result != ARCHIVE_EOF) {
        g_set_error(error, G_FILE_ERROR, G_FILE_ERROR_FAILED, "Failed do read comic: %s",
            archive_error_string(archive));

        archive_read_free(archive);
        nocchio_comic_free(comic);
        return NULL;
    }

    archive_read_free(archive);

    if (comic->pages->len == 0) {

        g_set_error_literal(
            error, G_FILE_ERROR, G_FILE_ERROR_FAILED, "Comic contains no supported images");

        nocchio_comic_free(comic);
        return NULL;
    }

    g_ptr_array_sort(comic->pages, compare_pages);

    return comic;
}

void nocchio_comic_free(NocchioComic *comic)
{

    if (comic == NULL) {
        return;
    }

    g_free(comic->path);
    g_ptr_array_unref(comic->pages);
    g_free(comic);
}

guint nocchio_comic_get_n_pages(const NocchioComic *comic) { return comic->pages->len; }

const char *nocchio_comic_get_page_name(const NocchioComic *comic, guint index)
{

    if (index >= comic->pages->len) {
        return NULL;
    }

    return g_ptr_array_index(comic->pages, index);
}
