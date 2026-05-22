#include <iostream>
#include <fstream>
#include <vector>
#include <algorithm>
#include <queue>
#include <string>
#include <chrono>
#include <filesystem>
#include <cstdlib>

using namespace std;
namespace fs = std::filesystem;

const string INPUT_FILE  = "data.csv";
const string OUTPUT_FILE = "sorted.txt";
const string TEMP_DIR    = "temp";
const size_t CHUNK_SIZE  = 80ull * 1024 * 1024;

int fieldIndex = 0;

inline bool isNumeric(int idx) {
    return idx == 0 || idx == 1 || idx == 4;
}

inline string getField(const string& line) {
    size_t start = 0;
    for (int i = 0; i < fieldIndex; i++)
        start = line.find(',', start) + 1;
    size_t end = line.find(',', start);
    return (end == string::npos) ? line.substr(start) : line.substr(start, end - start);
}

struct Node {
    double numKey{};
    string strKey;
    string line;
    int fileIndex;

    bool operator>(const Node& other) const {
        return isNumeric(fieldIndex) ? numKey > other.numKey : strKey > other.strKey;
    }
};

int main(int argc, char* argv[]) {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);

    auto start = chrono::high_resolution_clock::now();

    if (argc > 1) fieldIndex = stoi(argv[1]);
    if (!fs::exists(INPUT_FILE)) {
        cout << "ERROR=Файл data.csv не найден\n";
        return 1;
    }

    fs::create_directory(TEMP_DIR);

    ifstream input(INPUT_FILE);
    string header;
    getline(input, header);

    vector<string> tempFiles;
    vector<pair<double, string>> numChunk;
    vector<pair<string, string>> strChunk;

    string line;
    size_t currentSize = 0;
    int chunkIndex = 0;

    while (getline(input, line)) {
        string key = getField(line);

        if (isNumeric(fieldIndex))
            numChunk.emplace_back(strtod(key.c_str(), nullptr), line);
        else
            strChunk.emplace_back(key, line);

        currentSize += line.size();

        if (currentSize >= CHUNK_SIZE) {
            string tempName = TEMP_DIR + "/chunk_" + to_string(chunkIndex++) + ".tmp";
            ofstream temp(tempName);

            if (isNumeric(fieldIndex)) {
                sort(numChunk.begin(), numChunk.end());
                for (auto& p : numChunk) temp << p.second << '\n';
                numChunk.clear();
            } else {
                sort(strChunk.begin(), strChunk.end());
                for (auto& p : strChunk) temp << p.second << '\n';
                strChunk.clear();
            }

            temp.close();
            tempFiles.push_back(tempName);
            currentSize = 0;
        }
    }

    if (!numChunk.empty() || !strChunk.empty()) {
        string tempName = TEMP_DIR + "/chunk_" + to_string(chunkIndex++) + ".tmp";
        ofstream temp(tempName);

        if (isNumeric(fieldIndex)) {
            sort(numChunk.begin(), numChunk.end());
            for (auto& p : numChunk) temp << p.second << '\n';
        } else {
            sort(strChunk.begin(), strChunk.end());
            for (auto& p : strChunk) temp << p.second << '\n';
        }

        temp.close();
        tempFiles.push_back(tempName);
    }

    input.close();

    vector<ifstream> files(tempFiles.size());
    priority_queue<Node, vector<Node>, greater<Node>> pq;

    for (int i = 0; i < (int)tempFiles.size(); i++) {
        files[i].open(tempFiles[i]);
        if (getline(files[i], line)) {
            if (isNumeric(fieldIndex))
                pq.push({strtod(getField(line).c_str(), nullptr), "", line, i});
            else
                pq.push({0.0, getField(line), line, i});
        }
    }

    ofstream output(OUTPUT_FILE);
    output << header << '\n';

    while (!pq.empty()) {
        Node n = pq.top(); pq.pop();
        output << n.line << '\n';

        if (getline(files[n.fileIndex], line)) {
            if (isNumeric(fieldIndex))
                pq.push({strtod(getField(line).c_str(), nullptr), "", line, n.fileIndex});
            else
                pq.push({0.0, getField(line), line, n.fileIndex});
        }
    }
    output.close();

    for (auto& f : files) f.close();
    for (auto& t : tempFiles) fs::remove(t);

    try {
        fs::remove_all(TEMP_DIR);
    } catch (...) {}

    auto end = chrono::high_resolution_clock::now();
    double total = chrono::duration<double>(end - start).count();

    cout << "TOTAL_TIME=" << total << "\n";
    return 0;
}