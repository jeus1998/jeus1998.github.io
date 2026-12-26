---
layout: post
title: "다리 만들기 - 2146"
date: 2026-12-26 18:10:18 +0900
permalink: /coding-test/posts/boj-2146/
categories: ["코딩테스트", "백준"]
tags: ["백준", "Gold III"]
description: "백준 2146번 문제 풀이 (Gold III)"
coding_test_id: "boj-2146"
---
이 글은 [jeus1998/coding-test](https://github.com/jeus1998/coding-test/tree/main/%EB%B0%B1%EC%A4%80/Gold/2146.%E2%80%85%EB%8B%A4%EB%A6%AC%E2%80%85%EB%A7%8C%EB%93%A4%EA%B8%B0) 저장소의 풀이를 자동으로 가져온 기록입니다. 원본은 [Java 파일](https://github.com/jeus1998/coding-test/blob/main/%EB%B0%B1%EC%A4%80/Gold/2146.%E2%80%85%EB%8B%A4%EB%A6%AC%E2%80%85%EB%A7%8C%EB%93%A4%EA%B8%B0/%EB%8B%A4%EB%A6%AC%E2%80%85%EB%A7%8C%EB%93%A4%EA%B8%B0.java)에서 확인할 수 있습니다.

## 문제

### 문제 설명

<p>여러 섬으로 이루어진 나라가 있다. 이 나라의 대통령은 섬을 잇는 다리를 만들겠다는 공약으로 인기몰이를 해 당선될 수 있었다. 하지만 막상 대통령에 취임하자, 다리를 놓는다는 것이 아깝다는 생각을 하게 되었다. 그래서 그는, 생색내는 식으로 한 섬과 다른 섬을 잇는 다리 하나만을 만들기로 하였고, 그 또한 다리를 가장 짧게 하여 돈을 아끼려 하였다.</p>

<p>이 나라는 N×N크기의 이차원 평면상에 존재한다. 이 나라는 여러 섬으로 이루어져 있으며, 섬이란 동서남북으로 육지가 붙어있는 덩어리를 말한다. 다음은 세 개의 섬으로 이루어진 나라의 지도이다.</p>

<p style="text-align: center;"><img alt="" height="225" src="https://acmicpc.net/JudgeOnline/upload/201008/bri.PNG" width="243"></p>

<p>위의 그림에서 색이 있는 부분이 육지이고, 색이 없는 부분이 바다이다. 이 바다에 가장 짧은 다리를 놓아 두 대륙을 연결하고자 한다. 가장 짧은 다리란, 다리가 격자에서 차지하는 칸의 수가 가장 작은 다리를 말한다. 다음 그림에서 두 대륙을 연결하는 다리를 볼 수 있다.</p>

<p style="text-align: center;"><img alt="" height="220" src="https://acmicpc.net/JudgeOnline/upload/201008/b2.PNG" width="247"></p>

<p>물론 위의 방법 외에도 다리를 놓는 방법이 여러 가지 있으나, 위의 경우가 놓는 다리의 길이가 3으로 가장 짧다(물론 길이가 3인 다른 다리를 놓을 수 있는 방법도 몇 가지 있다).</p>

<p>지도가 주어질 때, 가장 짧은 다리 하나를 놓아 두 대륙을 연결하는 방법을 찾으시오.</p>

### 입력 

 <p>첫 줄에는 지도의 크기 N(100이하의 자연수)가 주어진다. 그 다음 N줄에는 N개의 숫자가 빈칸을 사이에 두고 주어지며, 0은 바다, 1은 육지를 나타낸다. 항상 두 개 이상의 섬이 있는 데이터만 입력으로 주어진다.</p>

### 출력 

 <p>첫째 줄에 가장 짧은 다리의 길이를 출력한다.</p>

## 풀이 코드

```java
import java.io.*;
import java.util.*;
public class Main {
    static int [] arx = {-1,1,0,0};
    static int [] ary = {0,0,-1,1};
    public static void main(String[] args) throws IOException{
        var br = new BufferedReader(new InputStreamReader(System.in));
        int n = Integer.parseInt(br.readLine());
        int [][] map = new int[n][n];
        StringTokenizer st;
        for (int i = 0; i < n; i++) {
            st = new StringTokenizer(br.readLine());
            for (int j = 0; j < n; j++) {
                map[i][j] = Integer.parseInt(st.nextToken());
            }
        }
        int count = 1;
        boolean [][] visited;
        Queue<int []> q = new LinkedList<>();
        for (int i = 0; i < n; i++) {
            for (int j = 0; j < n; j++) {
                if(map[i][j] == 1){
                   count++;
                   map[i][j] = count;
                   q.add(new int[]{i,j});
                   while (!q.isEmpty()){
                       int [] temp = q.poll();
                       for (int k = 0; k < 4 ; k++) {
                           int nx = temp[0] + arx[k];
                           int ny = temp[1] + ary[k];
                           if(0 <= nx && 0 <= ny && nx < n && ny < n){
                               if(map[nx][ny] == 1){
                                   map[nx][ny] = count;
                                   q.add(new int[]{nx,ny});
                               }
                           }
                       }
                   }
                }
            }
        }
        int min = Integer.MAX_VALUE;
        for (int i = 0; i < n; i++) {
            for (int j = 0; j < n ; j++) {
                if(map[i][j] != 0){
                    visited = new boolean[n][n];
                    visited[i][j] = true;
                    q.add(new int[]{i,j,0});
                    while (!q.isEmpty()){
                        int [] temp = q.poll();
                        for (int k = 0; k < 4; k++) {
                            int nx = temp[0] + arx[k];
                            int ny = temp[1] + ary[k];
                            if(0 <= nx && 0 <= ny && nx < n && ny < n){
                                if(!visited[nx][ny]){
                                    if(map[nx][ny] != 0 && map[i][j] != map[nx][ny]){
                                        min = Math.min(min , temp[2]);
                                        q.clear();
                                        break;
                                    }
                                    else if(map[nx][ny] == 0){
                                        visited[nx][ny] = true;
                                        q.add(new int[]{nx,ny,temp[2]+1});
                                    }
                                }
                            }
                        }
                    }
                }
            }
        }
        System.out.println(min);
    }
}
```
