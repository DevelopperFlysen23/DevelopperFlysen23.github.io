// nmea_parser.cpp - Minimal NMEA-0183 parser (standard library only).
//
// Parses a $GPRMC sentence into latitude, longitude, speed and fix validity.
// Build:  g++ -std=c++17 -O2 -o nmea_parser nmea_parser.cpp
// Run:    ./nmea_parser

#include <cstdint>
#include <cstdio>
#include <string>

struct GpsFix {
    bool valid = false;
    double lat = 0.0;
    double lon = 0.0;
    double speed_knots = 0.0;
};

// Compute the XOR checksum between '$' and '*'.
static bool checksum_ok(const std::string& sentence) {
    if (sentence.empty() || sentence[0] != '$') return false;
    std::size_t star = sentence.find('*');
    if (star == std::string::npos) return false;
    std::uint8_t xor_sum = 0;
    for (std::size_t i = 1; i < star; ++i)
        xor_sum ^= static_cast<std::uint8_t>(sentence[i]);
    char buf[3] = {0, 0, 0};
    std::snprintf(buf, sizeof(buf), "%02X", xor_sum);
    return sentence.compare(star + 1, 2, buf) == 0;
}

// Convert ddmm.mmmm / dddmm.mmmm + hemisphere to signed decimal degrees.
static double to_degrees(const std::string& value, const std::string& hemi) {
    if (value.empty()) return 0.0;
    std::size_t dot = value.find('.');
    if (dot == std::string::npos) return 0.0;
    std::size_t mstart = (dot >= 2) ? dot - 2 : 0;
    double deg = (mstart > 0) ? std::stod(value.substr(0, mstart)) : 0.0;
    double min = (mstart < value.size()) ? std::stod(value.substr(mstart)) : 0.0;
    double dec = deg + min / 60.0;
    if (hemi == "S" || hemi == "W") dec = -dec;
    return dec;
}

static std::string field(const std::string& s, std::size_t idx) {
    std::size_t start = 0, end = 0, field_no = 0;
    while (field_no < idx) {
        start = s.find(',', start);
        if (start == std::string::npos) return "";
        ++start;
        ++field_no;
    }
    end = s.find(',', start);
    if (end == std::string::npos) end = s.find('*', start);
    if (end == std::string::npos) end = s.size();
    return s.substr(start, end - start);
}

static GpsFix parse_rmc(const std::string& sentence) {
    GpsFix fix;
    if (!checksum_ok(sentence)) return fix;
    std::string status = field(sentence, 2);
    fix.valid = (status == "A");
    fix.lat = to_degrees(field(sentence, 3), field(sentence, 4));
    fix.lon = to_degrees(field(sentence, 5), field(sentence, 6));
    std::string spd = field(sentence, 7);
    if (!spd.empty()) fix.speed_knots = std::stod(spd);
    return fix;
}

int main() {
    const std::string rmc = "$GPRMC,123519,A,4807.038,N,01131.000,E,022.4,084.4,230394,,,A*37";
    GpsFix fix = parse_rmc(rmc);
    std::printf("valid=%d lat=%.5f lon=%.5f speed_kn=%.2f\n",
                fix.valid, fix.lat, fix.lon, fix.speed_knots);
    return 0;
}
