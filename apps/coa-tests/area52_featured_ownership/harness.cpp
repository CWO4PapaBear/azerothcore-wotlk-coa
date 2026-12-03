#include "Area52FeaturedOwnership.h"
#include <cassert>
int main()
{
    using namespace Area52Build;
    assert(CanEditFeaturedRecord(0, 123, true, true));
    assert(!CanEditFeaturedRecord(0, 123, false, true));
    assert(CanEditFeaturedRecord(456, 123, true, true));
    assert(!CanEditFeaturedRecord(456, 123, true, false));
    assert(CanEditFeaturedRecord(123, 123, false, false));
    std::string author;
    assert(ReadFeaturedAuthor("notes", "Original", author) && author == "Original");
    assert(ReadFeaturedAuthor("notes\n\n###AREA52_FEATURED_AUTHOR\nTeam Member", "Original", author) && author == "Team Member");
    assert(!ReadFeaturedAuthor("###AREA52_FEATURED_AUTHOR\n", "Original", author));
    assert(!ReadFeaturedAuthor("###AREA52_FEATURED_AUTHOR\n|Hlink", "Original", author));
    assert(!ReadFeaturedAuthor("###AREA52_FEATURED_AUTHOR\nOne\nextra", "Original", author));
    assert(!ReadFeaturedAuthor("###AREA52_FEATURED_AUTHOR\nOne\n\n###AREA52_FEATURED_AUTHOR\nTwo", "Original", author));
    assert(!ReadFeaturedAuthor("###AREA52_FEATURED_AUTHOR\n" + std::string(65, 'a'), "Original", author));
    assert(ReadFeaturedAuthor("###AREA52_FEATURED_AUTHOR\nTeam\n\n###OTHER\nvalue", "Original", author) && author == "Team");
}
