#include <mysql/mysql.h>
#include <array>
#include <cassert>
#include <cstdint>
#include <fstream>
#include <iostream>
#include <iterator>
#include <string>
#include <vector>

template<class T> T nativeRaw(void const* value)
{
    @RAW_GETTER@
}

int main(int argc, char** argv)
{
    assert(argc == 5);
    MYSQL* connection = mysql_init(nullptr);
    assert(mysql_real_connect(connection, nullptr, "root", nullptr, "fixture", 0, argv[1], 0));
    std::ifstream input(argv[2]);
    std::string query{std::istreambuf_iterator<char>(input), {}};
    MYSQL_STMT* statement = mysql_stmt_init(connection);
    assert(mysql_stmt_prepare(statement, query.data(), query.size()) == 0);
    std::uint32_t owner = std::stoul(argv[3]);
    MYSQL_BIND parameter{};
    parameter.buffer_type = MYSQL_TYPE_LONG;
    parameter.buffer = &owner;
    parameter.is_unsigned = true;
    assert(mysql_stmt_bind_param(statement, &parameter) == 0);
    assert(mysql_stmt_execute(statement) == 0);
    MYSQL_RES* metadata = mysql_stmt_result_metadata(statement);
    assert(mysql_num_fields(metadata) == 11);
    MYSQL_FIELD* fields = mysql_fetch_fields(metadata);
    std::array<MYSQL_BIND, 11> bindings{};
    std::array<std::array<char, 128>, 11> storage{};
    std::array<unsigned long, 11> lengths{};
    for (unsigned i = 0; i < 11; ++i)
    {
        bindings[i].buffer_type = fields[i].type;
        bindings[i].buffer = storage[i].data();
        bindings[i].buffer_length = storage[i].size();
        bindings[i].length = &lengths[i];
        bindings[i].is_unsigned = fields[i].flags & UNSIGNED_FLAG;
    }
    assert(mysql_stmt_bind_result(statement, bindings.data()) == 0);
    assert(mysql_stmt_store_result(statement) == 0);
    assert(mysql_stmt_fetch(statement) == 0);
    std::uint64_t expected = std::stoull(argv[4]);
    for (unsigned index : {2u, 8u})
    {
        std::uint64_t actual = nativeRaw<std::uint64_t>(storage[index].data());
        std::cout << "field=" << index << " mysql_type=" << fields[index].type
                  << " expected=" << expected << " native=" << actual << '\n';
        assert(fields[index].type == MYSQL_TYPE_LONGLONG);
        assert(actual == expected);
    }
    mysql_free_result(metadata);
    mysql_stmt_close(statement);
    mysql_close(connection);
}
