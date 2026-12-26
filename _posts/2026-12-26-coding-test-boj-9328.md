---
layout: post
title: "열쇠 - 9328"
date: 2026-12-26 22:57:15 +0900
permalink: /coding-test/posts/boj-9328/
categories: ["코딩테스트", "백준"]
tags: ["백준", "Gold I"]
description: "백준 9328번 문제 풀이 (Gold I)"
coding_test_id: "boj-9328"
---
이 글은 [jeus1998/coding-test](https://github.com/jeus1998/coding-test/tree/main/%EB%B0%B1%EC%A4%80/Gold/9328.%E2%80%85%EC%97%B4%EC%87%A0) 저장소의 풀이를 자동으로 가져온 기록입니다. 원본은 [Java 파일](https://github.com/jeus1998/coding-test/blob/main/%EB%B0%B1%EC%A4%80/Gold/9328.%E2%80%85%EC%97%B4%EC%87%A0/%EC%97%B4%EC%87%A0.java)에서 확인할 수 있습니다.

## 문제

### 문제 설명

<p>상근이는&nbsp;1층 빌딩에 침입해 매우 중요한 문서를 훔쳐오려고 한다. 상근이가 가지고 있는 평면도에는 문서의 위치가 모두 나타나 있다. 빌딩의 문은 모두 잠겨있기 때문에, 문을 열려면 열쇠가 필요하다. 상근이는 일부 열쇠를 이미 가지고 있고, 일부 열쇠는 빌딩의 바닥에 놓여져 있다. 상근이는 상하좌우로만 이동할&nbsp;수 있다.</p>

<p>상근이가 훔칠 수 있는 문서의 최대 개수를 구하는 프로그램을 작성하시오.</p>

### 입력 

 <p>첫째 줄에 테스트 케이스의 개수가 주어진다. 테스트 케이스의 수는 100개를 넘지 않는다.</p>

<p>각 테스트 케이스의 첫째 줄에는 지도의 높이와 너비 h와 w (2 ≤ h, w ≤ 100)가 주어진다. 다음 h개 줄에는 빌딩을 나타내는 w개의 문자가 주어지며, 각 문자는 다음 중 하나이다.</p>

<ul>
<li>'.'는 빈 공간을 나타낸다.</li>
<li>'*'는 벽을 나타내며, 상근이는 벽을 통과할 수 없다.</li>
<li>'\$'는 상근이가 훔쳐야하는 문서이다.</li>
<li>알파벳 대문자는 문을 나타낸다.</li>
<li>알파벳 소문자는 열쇠를 나타내며, 그 문자의 대문자인 모든 문을 열 수 있다.</li>
</ul>

<p>마지막 줄에는 상근이가 이미 가지고 있는 열쇠가 공백없이 주어진다. 만약, 열쇠를 하나도 가지고 있지 않는 경우에는 "0"이 주어진다.</p>

<p>상근이는 처음에는 빌딩의 밖에 있으며, 빌딩 가장자리의 벽이 아닌 곳을 통해 빌딩 안팎을 드나들 수 있다. 각각의 문에 대해서, 그 문을 열 수 있는 열쇠의 개수는 0개, 1개, 또는 그 이상이고, 각각의 열쇠에 대해서, 그 열쇠로 열 수 있는 문의 개수도 0개, 1개, 또는 그 이상이다. 열쇠는 여러 번 사용할 수 있다.</p>

### 출력 

 <p>각 테스트 케이스 마다, 상근이가 훔칠 수 있는 문서의 최대 개수를 출력한다.</p>

## 풀이 코드

```java
import java.io.*;
import java.util.*;
public class Main {
    static int [] arx = {-1,1,0,0};
    static int [] ary = {0,0,-1,1};
    static int n, m;
    static int [][] map;
    static Deque<int []> dq;
    static Set<Integer> keys;
    static boolean [][] visited;
    static int sum;

    // a ~ z : 49 ~ 74  A ~ Z = 17 ~ 42
    public static void main(String[] args) throws IOException{
        var br = new BufferedReader(new InputStreamReader(System.in));
        int t = Integer.parseInt(br.readLine());
        var sb = new StringBuilder();

        while (t-->0){
             sum = 0;
             StringTokenizer st = new StringTokenizer(br.readLine());
             n = Integer.parseInt(st.nextToken()); m = Integer.parseInt(st.nextToken());
             map = new int[n][m];
             visited = new boolean[n][m];
             dq = new LinkedList<>();
             keys = new HashSet<>();
             for (int i = 0; i < n; i++) {
                String input = br.readLine();
                for (int j = 0; j < m; j++) {
                    char temp = input.charAt(j);
                    if(temp == '.') continue;

                    if(temp == '*') map[i][j] = -1;
                    else if(temp == '$') map[i][j] = -2;
                    else {
                        map[i][j] = temp - '0';
                    }
                }
             }
             String key = br.readLine();
             for (int i = 0; i < key.length(); i++) {
                 int temp = key.charAt(i) - '0';
                 if(temp == 0) break;
                 keys.add(temp);
             }
             game();
             sb.append(sum).append("\n");
        }
        System.out.println(sb);
    }
    public static void game(){
        int cnt = 0;
        // a ~ z : 49 ~ 74  A ~ Z = 17 ~ 42
        int [] check_x = {0, n - 1};
        int [] check_y = {0, m - 1};
        while (true){
               int size = dq.size();
               for (int i = 0; i < size; i++) {
                   int [] temp = dq.pollFirst();
                   for (int j = 0; j < 4; j++) {
                       int nx = temp[0] + arx[j];
                       int ny = temp[1] + ary[j];
                       if(!validation(nx,ny) || visited[nx][ny] || map[nx][ny] == -1) continue;

                       if(17 <= map[nx][ny] && map[nx][ny] <= 42){
                           if(keys.contains(map[nx][ny] + 32)){
                                 visited[nx][ny] = true;
                                 dq.addLast(new int[]{nx,ny});
                           }
                           continue;
                       }

                       visited[nx][ny] = true;
                       dq.addLast(new int[]{nx,ny});
                       if(map[nx][ny] == -2){ // 문서
                           sum++;
                       }
                       else if(map[nx][ny] != 0){
                           keys.add(map[nx][ny]);
                       }
                   }
                   dq.addLast(temp);
               }

            for (int i = 0; i < m; i++) {
                for (int j = 0; j < 2; j++) {
                    int x = check_x[j];
                    if(visited[x][i] || map[x][i] == -1) continue;

                    if(17 <= map[x][i] && map[x][i] <= 42){
                        if(keys.contains(map[x][i] + 32)){
                            visited[x][i] = true;
                            dq.addLast(new int[]{x,i});
                        }
                        continue;
                    }

                    visited[x][i] = true;
                    dq.addLast(new int[]{x,i});
                    if(map[x][i] == -2){ // 문서
                        sum++;
                    }
                    else if(map[x][i] != 0){
                        keys.add(map[x][i]);
                    }

                }
            }

            for (int i = 0; i < n; i++) {
                for (int j = 0; j < 2; j++) {
                    int y = check_y[j];
                    if(visited[i][y] || map[i][y] == -1) continue;

                    if(17 <= map[i][y] && map[i][y] <= 42){
                        if(keys.contains(map[i][y] + 32)){
                            visited[i][y] = true;
                            dq.addLast(new int[]{i,y});
                        }
                        continue;
                    }

                    visited[i][y] = true;
                    dq.addLast(new int[]{i,y});
                    if(map[i][y] == -2){ // 문서
                        sum++;
                    }
                    else if(map[i][y] != 0){
                        keys.add(map[i][y]);
                    }
                }
            }

            if(size == dq.size()){
                break;
            }

        }
    }
    public static boolean validation(int nx, int ny){
        if (0 <= nx && 0 <= ny && nx < n && ny < m) return true;
        return false;
    }
}
```
