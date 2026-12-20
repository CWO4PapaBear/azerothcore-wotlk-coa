#ifndef AREA52_TRICK_NAMED_CLIENT_CATALOG_H
#define AREA52_TRICK_NAMED_CLIENT_CATALOG_H
#include <array>
#include <cstdint>
namespace Area52TrickClient
{
struct Binding { std::uint32_t target, helper, row; };

inline constexpr std::array<Binding, 8> Bindings = {{
    {2643, 9901000, 9223891},
    {14288, 9901001, 9223892},
    {14289, 9901002, 9223893},
    {14290, 9901003, 9223894},
    {25294, 9901004, 9223895},
    {27021, 9901005, 9223896},
    {49047, 9901006, 9223897},
    {49048, 9901007, 9223898}
}};
}
#endif
