---
layout: post
title: "비숍 - 1799"
date: 2026-12-23 20:45:15 +0900
permalink: /coding-test/posts/boj-1799/
categories: ["코딩테스트", "백준"]
tags: ["백준", "Platinum V"]
description: "백준 1799번 문제 풀이 (Platinum V)"
coding_test_id: "boj-1799"
---
이 글은 [jeus1998/coding-test](https://github.com/jeus1998/coding-test/tree/main/%EB%B0%B1%EC%A4%80/Platinum/1799.%E2%80%85%EB%B9%84%EC%88%8D) 저장소의 풀이를 자동으로 가져온 기록입니다. 원본은 [Java 파일](https://github.com/jeus1998/coding-test/blob/main/%EB%B0%B1%EC%A4%80/Platinum/1799.%E2%80%85%EB%B9%84%EC%88%8D/%EB%B9%84%EC%88%8D.java)에서 확인할 수 있습니다.

## 문제

### 문제 설명

<p>서양 장기인 체스에는 대각선 방향으로 움직일 수 있는 비숍(bishop)이 있다. &lt; 그림 1 &gt;과 같은 정사각형 체스판 위에 B라고 표시된 곳에 비숍이 있을 때 비숍은 대각선 방향으로 움직여 O로 표시된 칸에 있는 다른 말을 잡을 수 있다.</p>

<p style="text-align: center;"><img alt="" src="https://upload.acmicpc.net/c3f4ac55-3e37-4bed-a381-7d407b2f9b4f/-/preview/" style="width: 211px; height: 212px;"></p>

<p style="text-align: center;">&lt; 그림 1 &gt;</p>

<p>그런데 체스판 위에는 비숍이 놓일 수 없는 곳이 있다. &lt; 그림 2 &gt;에서 체스판에 색칠된 부분은 비숍이 놓일 수 없다고 하자. 이와 같은 체스판에 서로가 서로를 잡을 수 없도록 하면서 비숍을 놓는다면 &lt; 그림 3 &gt;과 같이 최대 7개의 비숍을 놓을 수 있다.  색칠된 부분에는 비숍이 놓일 수 없지만 지나갈 수는 있다.</p>

<p style="text-align: center;"><img alt="" src="https://upload.acmicpc.net/3d44f5a2-bd28-41bd-9959-0f8f8bfbff3f/-/preview/" style="width: 176px; height: 174px;"></p>

<p style="text-align: center;">&lt; 그림 2 &gt;</p>

<p style="text-align: center;"><img alt="" src="https://upload.acmicpc.net/49405f78-09c9-4220-8687-ec3269dd6c1b/-/preview/" style="width: 176px; height: 174px;"></p>

<p style="text-align: center;">&lt; 그림 3 &gt;</p>

<p>정사각형 체스판의 한 변에 놓인 칸의 개수를 체스판의 크기라고 한다. 체스판의 크기와 체스판 각 칸에 비숍을 놓을 수 있는지 없는지에 대한 정보가 주어질 때, 서로가 서로를 잡을 수 없는 위치에 놓을 수 있는 비숍의 최대 개수를 구하는 프로그램을 작성하시오.</p>

### 입력 

 <p>첫째 줄에 체스판의 크기가 주어진다. 체스판의 크기는 10이하의 자연수이다. 둘째 줄부터 아래의 예와 같이 체스판의 각 칸에 비숍을 놓을 수 있는지 없는지에 대한 정보가 체스판 한 줄 단위로 한 줄씩 주어진다. 비숍을 놓을 수 있는 곳에는 1, 비숍을 놓을 수 없는 곳에는 0이 빈칸을 사이에 두고 주어진다.</p>

### 출력 

 <p>첫째 줄에 주어진 체스판 위에 놓을 수 있는 비숍의 최대 개수를 출력한다.</p>

## 풀이 코드

```java
import java.io.*;
import java.util.*;
public class Main {
    static int n; static int [][] init;
    static boolean [] up;
    static boolean [] down;
    static int black_max;
    static int white_max;
    public static void main(String[] args) throws IOException{
        var br = new BufferedReader(new InputStreamReader(System.in));
        n = Integer.parseInt(br.readLine());
        init = new int[n][n];
        for (int i = 0; i < n; i++) {
            StringTokenizer st = new StringTokenizer(br.readLine());
            for (int j = 0; j < n; j++) {
                init[i][j] = Integer.parseInt(st.nextToken());
            }
        }
        up   = new boolean[(n*2)-1];   // 0, 1, 2, 3, 4, 5, 6 -> x + y
        down = new boolean[(n*2)-1];   // 0, 1, 2, 3, 4, 5, 6 -> x + y + (n-1)
        black(0, 0);
        white(0, 0);
        System.out.println(black_max + white_max);    
    }
    static void black(int depth, int cnt){ // x + y 가 짝수면 black
        boolean flag = true;
        for (int i = cnt; i < n * n; i++) {
            int x = i / n;
            int y = i % n;
            if((x + y) % 2 == 1)continue;
            if(init[x][y] == 0) continue;
            if(!up[x+y] && !down[x-y+n-1]){
                up[x+y] = true;
                down[x-y+n-1] = true;
                flag = false;
                black(depth + 1, i);
                up[x+y] = false;
                down[x-y+n-1] = false;
            }
        }
        if(flag && black_max < depth){
            black_max = depth;
        }
    }
    static void white(int depth, int cnt){ // x + y가 홀수면 white
        boolean flag = true;
        for (int i = cnt; i < n * n; i++) {
            int x = i / n;
            int y = i % n;
            if((x + y) % 2 == 0) continue;
            if(init[x][y] == 0)  continue;
            if(!up[x+y] && !down[x-y+n-1]){
                up[x+y] = true;
                down[x-y+n-1] = true;
                flag = false;
                white(depth + 1, i);
                up[x+y] = false;
                down[x-y+n-1] = false;
            }
        }
        if(flag && white_max < depth){
            white_max = depth;
        }
    }
}
```
