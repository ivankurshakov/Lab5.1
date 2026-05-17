#include <iostream>
#include <fstream>
#include <sstream>
#include <vector>
#include <string>
#include <algorithm>
#include <queue>
#include <chrono>

using namespace std;

const string HEADER = "id,brand,model,year,price,mileage,color,fuel_type";

vector<string> split_csv(const string& line) {
    vector<string> out;
    stringstream ss(line);
    string tok;
    while (getline(ss, tok, ','))
        out.push_back(tok);
    return out;
}

bool less_row(const vector<string>& a, const vector<string>& b, int idx) {
    if (idx == 1 || idx == 2 || idx == 6 || idx == 7)
        return a[idx] < b[idx];
    return stod(a[idx]) < stod(b[idx]);
}

struct Node {
    vector<string> row;
    int file_idx;
    int key_idx;
    bool descending;
    bool operator>(const Node& other) const {
        if (descending)
            return less_row(row, other.row, key_idx);
        return !less_row(row, other.row, key_idx);
    }
};

void fast_sort(int sort_idx, bool descending) {
    auto s1 = chrono::high_resolution_clock::now();
    ifstream in("data.csv");
    string line;
    getline(in, line);

    const long long MEM = 100LL * 1024 * 1024;
    vector<string> chunk;
    long long chunk_mem = 0;
    vector<string> temps;
    int chunk_id = 0;

    auto flush_chunk = [&]() {
        if (chunk.empty()) return;
        vector<vector<string>> rows;
        for (const string& ln : chunk)
            rows.push_back(split_csv(ln));
        if (descending) {
            sort(rows.begin(), rows.end(), [&](const vector<string>& a, const vector<string>& b) {
                return less_row(b, a, sort_idx);
            });
        } else {
            sort(rows.begin(), rows.end(), [&](const vector<string>& a, const vector<string>& b) {
                return less_row(a, b, sort_idx);
            });
        }
        string name = "p_" + to_string(chunk_id++) + ".tmp";
        ofstream out(name);
        for (const auto& r : rows) {
            for (size_t i = 0; i < r.size(); ++i) {
                if (i) out << ",";
                out << r[i];
            }
            out << "\n";
        }
        temps.push_back(name);
        chunk.clear();
        chunk_mem = 0;
    };

    while (getline(in, line)) {
        if (line.empty()) continue;
        chunk.push_back(line);
        chunk_mem += (long long)line.size() + 1;
        if (chunk_mem >= MEM)
            flush_chunk();
    }
    flush_chunk();
    in.close();
    auto s2 = chrono::high_resolution_clock::now();

    auto m1 = chrono::high_resolution_clock::now();
    priority_queue<Node, vector<Node>, greater<Node>> pq;
    vector<ifstream*> streams;

    for (int i = 0; i < (int)temps.size(); ++i) {
        ifstream* s = new ifstream(temps[i]);
        string row;
        if (getline(*s, row) && !row.empty())
            pq.push({split_csv(row), i, sort_idx, descending});
        streams.push_back(s);
    }

    ofstream res("sorted_cpp.txt");
    res << HEADER << "\n";
    while (!pq.empty()) {
        Node top = pq.top();
        pq.pop();
        for (size_t i = 0; i < top.row.size(); ++i) {
            if (i) res << ",";
            res << top.row[i];
        }
        res << "\n";
        string row;
        if (getline(*streams[top.file_idx], row) && !row.empty())
            pq.push({split_csv(row), top.file_idx, sort_idx, descending});
    }
    for (auto s : streams) {
        s->close();
        delete s;
    }
    for (const string& t : temps)
        remove(t.c_str());
    auto m2 = chrono::high_resolution_clock::now();

    cout << chrono::duration<double>(s2 - s1).count() << endl;
    cout << chrono::duration<double>(m2 - m1).count() << endl;
}

int main(int argc, char* argv[]) {
    int key = (argc > 1) ? stoi(argv[1]) : 4;
    bool descending = (argc > 2) && stoi(argv[2]) == 1;
    fast_sort(key, descending);
    return 0;
}
