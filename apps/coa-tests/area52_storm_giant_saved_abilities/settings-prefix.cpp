#define ASSERT(value) assert(value)
template<class T>using Optional=std::optional<T>;
bool StringEqualI(std::string_view lhs,std::string_view rhs){return lhs==rhs;}
namespace Acore::Impl::StringConvertImpl {
template<class T,class=void>struct For;
@INTEGRAL@
}
namespace Acore {
@WRAPPER@
std::vector<std::string_view> Tokenize(std::string_view,char,bool);
}
@TOKENIZE@
struct PlayerSetting {uint32 value=0;PlayerSetting()=default;PlayerSetting(uint32 v):value(v){}};
using PlayerSettingVector=std::vector<PlayerSetting>;
struct Field {std::string value;template<class T>T Get()const{return value;}};
struct Rows {
    std::vector<std::array<Field,2>> rows;unsigned at=0;
    Field* Fetch(){return rows.at(at).data();}
    bool NextRow(){return ++at<rows.size();}
};
using PreparedQueryResult=std::shared_ptr<Rows>;
constexpr unsigned CONFIG_PLAYER_SETTINGS_ENABLED=1;
struct World {bool optional=false;bool getBoolConfig(unsigned)const{return optional;}} world,*sWorld=&world;

struct Session {bool loading=true;bool PlayerLoading()const{return loading;}};
