// infer.cpp
// k-Nearest-Neighbors inference in standard C++ (no external libraries).
// Reads the model exported by python/train_knn.py (python/model.json) and
// classifies a 4-feature input vector supplied on the command line.
//
// Example:
//   infer.exe 5.8 2.8 5.1 2.4
//
// Compile (no build step required by this repo, but for reference):
//   g++ -std=c++17 -O2 infer.cpp -o infer

#include <algorithm>
#include <cmath>
#include <cstdlib>
#include <fstream>
#include <iomanip>
#include <iostream>
#include <map>
#include <sstream>
#include <string>
#include <vector>

namespace {

struct JsonValue {
    enum Type { Null, Number, Str, Bool, Array, Object } type = Null;
    double num = 0.0;
    std::string str;
    bool boolean = false;
    std::vector<JsonValue> arr;
    std::vector<std::pair<std::string, JsonValue>> obj;

    const JsonValue* find(const std::string& key) const {
        for (const auto& kv : obj) {
            if (kv.first == key) return &kv.second;
        }
        return nullptr;
    }
};

class JsonParser {
public:
    explicit JsonParser(const std::string& src) : s_(src) {}

    JsonValue parse() {
        skipWs();
        return parseValue();
    }

private:
    const std::string& s_;
    size_t i_ = 0;

    void skipWs() {
        while (i_ < s_.size() &&
               (s_[i_] == ' ' || s_[i_] == '\t' || s_[i_] == '\n' || s_[i_] == '\r')) {
            ++i_;
        }
    }

    JsonValue parseValue() {
        skipWs();
        if (i_ >= s_.size()) return JsonValue{};
        char c = s_[i_];
        if (c == '{') return parseObject();
        if (c == '[') return parseArray();
        if (c == '"') return parseStringValue();
        if (c == 't' || c == 'f') return parseBool();
        if (c == '-' || (c >= '0' && c <= '9')) return parseNumber();
        return JsonValue{};
    }

    JsonValue parseObject() {
        JsonValue v;
        v.type = JsonValue::Object;
        ++i_;  // consume '{'
        skipWs();
        if (i_ < s_.size() && s_[i_] == '}') { ++i_; return v; }
        while (true) {
            skipWs();
            std::string key = parseRawString();
            skipWs();
            if (i_ < s_.size() && s_[i_] == ':') ++i_;
            JsonValue val = parseValue();
            v.obj.emplace_back(std::move(key), std::move(val));
            skipWs();
            if (i_ < s_.size() && s_[i_] == ',') { ++i_; continue; }
            if (i_ < s_.size() && s_[i_] == '}') { ++i_; break; }
            break;
        }
        return v;
    }

    JsonValue parseArray() {
        JsonValue v;
        v.type = JsonValue::Array;
        ++i_;  // consume '['
        skipWs();
        if (i_ < s_.size() && s_[i_] == ']') { ++i_; return v; }
        while (true) {
            JsonValue val = parseValue();
            v.arr.push_back(std::move(val));
            skipWs();
            if (i_ < s_.size() && s_[i_] == ',') { ++i_; continue; }
            if (i_ < s_.size() && s_[i_] == ']') { ++i_; break; }
            break;
        }
        return v;
    }

    std::string parseRawString() {
        if (i_ < s_.size() && s_[i_] == '"') ++i_;
        std::string out;
        while (i_ < s_.size() && s_[i_] != '"') {
            if (s_[i_] == '\\' && i_ + 1 < s_.size()) {
                char esc = s_[i_ + 1];
                if (esc == 'n') out += '\n';
                else if (esc == 't') out += '\t';
                else out += esc;
                i_ += 2;
            } else {
                out += s_[i_++];
            }
        }
        if (i_ < s_.size() && s_[i_] == '"') ++i_;
        return out;
    }

    JsonValue parseStringValue() {
        JsonValue v;
        v.type = JsonValue::Str;
        v.str = parseRawString();
        return v;
    }

    JsonValue parseBool() {
        JsonValue v;
        v.type = JsonValue::Bool;
        if (s_.compare(i_, 4, "true") == 0) { v.boolean = true; i_ += 4; }
        else { v.boolean = false; i_ += 5; }
        return v;
    }

    JsonValue parseNumber() {
        size_t start = i_;
        if (i_ < s_.size() && s_[i_] == '-') ++i_;
        while (i_ < s_.size() &&
               ((s_[i_] >= '0' && s_[i_] <= '9') || s_[i_] == '.' ||
                s_[i_] == 'e' || s_[i_] == 'E' || s_[i_] == '+' || s_[i_] == '-')) {
            ++i_;
        }
        JsonValue v;
        v.type = JsonValue::Number;
        v.num = std::stod(s_.substr(start, i_ - start));
        return v;
    }
};

std::string readFile(const std::string& path) {
    std::ifstream fh(path, std::ios::binary);
    if (!fh) {
        std::cerr << "Cannot open file: " << path << "\n";
        std::exit(1);
    }
    std::ostringstream ss;
    ss << fh.rdbuf();
    return ss.str();
}

}  // namespace

int main(int argc, char** argv) {
    if (argc < 5) {
        std::cerr << "Usage: " << (argc > 0 ? argv[0] : "infer")
                  << " <sepal_length> <sepal_width> <petal_length> <petal_width>\n";
        return 1;
    }

    std::vector<double> query(4);
    for (int k = 0; k < 4; ++k) query[k] = std::atof(argv[k + 1]);

    std::string modelPath = "python/model.json";
    JsonParser parser(readFile(modelPath));
    JsonValue model = parser.parse();

    const JsonValue* kVal = model.find("k");
    const JsonValue* meanVal = model.find("scaler_mean");
    const JsonValue* stdVal = model.find("scaler_std");
    const JsonValue* dataVal = model.find("training_data");
    const JsonValue* labelsVal = model.find("labels");
    const JsonValue* classesVal = model.find("classes");

    if (!kVal || !meanVal || !stdVal || !dataVal || !labelsVal || !classesVal) {
        std::cerr << "model.json is missing required fields.\n";
        return 1;
    }

    int k = static_cast<int>(kVal->num);
    const auto& mean = meanVal->arr;
    const auto& std = stdVal->arr;
    const auto& data = dataVal->arr;
    const auto& labels = labelsVal->arr;
    const auto& classes = classesVal->arr;

    size_t nTrain = data.size();
    size_t nFeat = data.empty() ? 0 : data[0].arr.size();

    // Standardize the query with training statistics.
    std::vector<double> q(nFeat);
    for (size_t f = 0; f < nFeat; ++f) {
        q[f] = (query[f] - mean[f].num) / (std[f].num == 0.0 ? 1.0 : std[f].num);
    }

    // Euclidean distance to every training sample.
    std::vector<double> dists(nTrain);
    for (size_t t = 0; t < nTrain; ++t) {
        double s = 0.0;
        for (size_t f = 0; f < nFeat; ++f) {
            double d = q[f] - data[t].arr[f].num;
            s += d * d;
        }
        dists[t] = std::sqrt(s);
    }

    // Select k nearest neighbors.
    std::vector<size_t> idx(nTrain);
    for (size_t t = 0; t < nTrain; ++t) idx[t] = t;
    std::partial_sort(idx.begin(), idx.begin() + k, idx.end(),
                      [&](size_t a, size_t b) { return dists[a] < dists[b]; });

    // Majority vote over neighbor labels.
    std::map<int, int> votes;
    for (int n = 0; n < k; ++n) votes[static_cast<int>(labels[idx[n]].num)]++;
    int bestLabel = votes.begin()->first;
    int bestCount = -1;
    for (const auto& kv : votes) {
        if (kv.second > bestCount) { bestCount = kv.second; bestLabel = kv.first; }
    }

    std::cout << "Input vector (sepal_length, sepal_width, petal_length, petal_width):\n";
    std::cout << "  " << query[0] << " " << query[1] << " " << query[2] << " " << query[3] << "\n";
    std::cout << "Predicted species: " << classes[bestLabel].str << "\n";
    std::cout << "k=" << k << " nearest neighbors:\n";
    std::cout << std::fixed << std::setprecision(4);
    for (int n = 0; n < k; ++n) {
        size_t t = idx[n];
        std::cout << "  rank " << (n + 1) << "  dist=" << dists[t]
                  << "  species=" << classes[static_cast<int>(labels[t].num)].str << "\n";
    }
    return 0;
}
