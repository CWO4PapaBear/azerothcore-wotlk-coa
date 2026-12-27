#include <cassert>
#include "Area52BuildProtocol.h"
int main()
{
 std::vector<std::uint8_t> wire={@WIRE@},expected={@EXPECTED@};Area52Build::Entry original;
 assert(Area52Build::Decode(wire,original));assert(Area52Build::Encode(original)==wire);assert(original.Name==@NAME@);
 auto old=original.Description;original.Description=@DESCRIPTION@;auto modified=Area52Build::Encode(original);assert(modified==expected);
 Area52Build::Entry decoded;assert(Area52Build::Decode(modified,decoded));assert(decoded.Description==original.Description);decoded.Description=old;assert(Area52Build::Encode(decoded)==wire);
}
