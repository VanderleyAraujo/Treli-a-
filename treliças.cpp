#include <bits/stdc++.h>
using namespace std;

struct Node{
    string name;
    double x, y;
    double fx,  fy;
    char vinculo;
};

struct bar{
    int node1, node2;
};

int main(){
    
     

    int n,m;
    cin >> n;
    
    vector<Node> node(n);

    for(int i = 0; i < n; i++){
        char trash;
        cin >> node[i].name >> trash >> node[i].x >> trash >> node[i].y ;
    }

    vector<vector<int>> adj(n, vector<int>(n));
    for (int i = 0; i < n; i++){
        for (int j = 0; j < n; j++){
            cin >> adj[i][j];
        }
    }

    for(int i = 0; i< n; i++){
        cin >> node[i].fx >> node[i].fy ;
    }

    for(int i = 0; i< n; i++){
        cin >> node[i].vinculo ;
    }


    return 0;
}
