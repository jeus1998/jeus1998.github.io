---
layout: post
title: "행성 터널 - 2887"
date: 2026-12-23 21:48:29 +0900
permalink: /coding-test/posts/boj-2887/
categories: ["코딩테스트", "백준"]
tags: ["백준", "Platinum V"]
description: "백준 2887번 문제 풀이 (Platinum V)"
coding_test_id: "boj-2887"
---
이 글은 [jeus1998/coding-test](https://github.com/jeus1998/coding-test/tree/main/%EB%B0%B1%EC%A4%80/Platinum/2887.%E2%80%85%ED%96%89%EC%84%B1%E2%80%85%ED%84%B0%EB%84%90) 저장소의 풀이를 자동으로 가져온 기록입니다. 원본은 [Java 파일](https://github.com/jeus1998/coding-test/blob/main/%EB%B0%B1%EC%A4%80/Platinum/2887.%E2%80%85%ED%96%89%EC%84%B1%E2%80%85%ED%84%B0%EB%84%90/%ED%96%89%EC%84%B1%E2%80%85%ED%84%B0%EB%84%90.java)에서 확인할 수 있습니다.

## 문제

### 문제 설명

<p>
때는 2040년, 이민혁은 우주에 자신만의 왕국을 만들었다. 왕국은 N개의 행성으로 이루어져 있다. 민혁이는 이 행성을 효율적으로 지배하기 위해서 행성을 연결하는 터널을 만들려고 한다.</p>

<p>
행성은 3차원 좌표위의 한 점으로 생각하면 된다. 두 행성 A(x<sub>A</sub>, y<sub>A</sub>, z<sub>A</sub>)와 B(x<sub>B</sub>, y<sub>B</sub>, z<sub>B</sub>)를 터널로 연결할 때 드는 비용은 min(|x<sub>A</sub>-x<sub>B</sub>|, |y<sub>A</sub>-y<sub>B</sub>|, |z<sub>A</sub>-z<sub>B</sub>|)이다.</p>

<p>
민혁이는 터널을 총 N-1개 건설해서 모든 행성이 서로 연결되게 하려고 한다. 이때, 모든 행성을 터널로 연결하는데 필요한 최소 비용을 구하는 프로그램을 작성하시오.</p>

### 입력 

 <p>
첫째 줄에 행성의 개수 N이 주어진다. (1 ≤ N ≤ 100,000) 다음 N개 줄에는 각 행성의 x, y, z좌표가 주어진다. 좌표는 -10<sup>9</sup>보다 크거나 같고, 10<sup>9</sup>보다 작거나 같은 정수이다. 한 위치에 행성이 두 개 이상 있는 경우는 없다.&nbsp;</p>

### 출력 

 <p>
첫째 줄에 모든 행성을 터널로 연결하는데 필요한 최소 비용을 출력한다.</p>

## 풀이 코드

```java
import java.util.*;
import java.io.*;
public class Main {
    static int [] parent;
    static PriorityQueue<int[]> pq;
    public static void main(String[] args) throws IOException{
        var br = new BufferedReader(new InputStreamReader(System.in));
        StringTokenizer st;

        int n = Integer.parseInt(br.readLine());

        ArrayList<int[]> list = new ArrayList<>();

        parent = new int[n+1];
        for (int i = 1; i <= n; i++) {
            parent[i] = i;
            st = new StringTokenizer(br.readLine());

            int x = Integer.parseInt(st.nextToken());
            int y = Integer.parseInt(st.nextToken());
            int z = Integer.parseInt(st.nextToken());

            list.add(new int[]{i, x, y, z});
        }

        // o[0] = 시작 정점 o[1] = 도착 정점 o[2] = 두 정점 사이의 간격
        pq = new PriorityQueue<>(Comparator.comparingInt(o -> o[2]));

        // x를 기준으로 오름차순 정렬
        Collections.sort(list, Comparator.comparingInt(o -> o[1]));
        calculate(list, 1);

        // y를 기준으로 오름차순 정렬
        Collections.sort(list, Comparator.comparingInt(o -> o[2]));
        calculate(list, 2);

        // z를 기준으로 오름차순 정렬
        Collections.sort(list, Comparator.comparingInt(o -> o[3]));
        calculate(list, 3);

        int cnt = 0;
        long cost = 0;
        while (!pq.isEmpty() && cnt < n - 1){
            int [] temp = pq.poll();
            if(find(temp[0]) == find(temp[1])) continue;
            cnt++;
            cost += temp[2];
            union(temp[0], temp[1]);
        }
        System.out.println(cost);
    }
    public static void calculate(ArrayList<int[]> list, int num){
        int size = list.size();
        for (int i = 0; i < size - 1; i++) {
            int min = Math.abs(list.get(i)[num] - list.get(i+1)[num]);
            pq.add(new int[]{list.get(i)[0], list.get(i+1)[0], min});
        }
    }

    public static int find(int x){
        if(parent[x] == x) return x;
        return parent[x] = find(parent[x]);
    }
    public static void union(int x, int y){
        x = find(x);
        y = find(y);
        if(x > y) parent[x] = y;
        else parent[y] = x;
    }
}
```
