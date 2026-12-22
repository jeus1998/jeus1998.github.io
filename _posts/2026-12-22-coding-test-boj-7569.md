---
layout: post
title: "토마토 - 7569"
date: 2026-12-22 21:58:23 +0900
permalink: /coding-test/posts/boj-7569/
categories: ["코딩테스트", "백준"]
tags: ["백준", "Gold V"]
description: "백준 7569번 문제 풀이 (Gold V)"
coding_test_id: "boj-7569"
---
이 글은 [jeus1998/coding-test](https://github.com/jeus1998/coding-test/tree/main/%EB%B0%B1%EC%A4%80/Gold/7569.%E2%80%85%ED%86%A0%EB%A7%88%ED%86%A0) 저장소의 풀이를 자동으로 가져온 기록입니다. 원본은 [Java 파일](https://github.com/jeus1998/coding-test/blob/main/%EB%B0%B1%EC%A4%80/Gold/7569.%E2%80%85%ED%86%A0%EB%A7%88%ED%86%A0/%ED%86%A0%EB%A7%88%ED%86%A0.java)에서 확인할 수 있습니다.

## 문제

### 문제 설명

<p>철수의 토마토 농장에서는 토마토를 보관하는 큰 창고를 가지고 있다. 토마토는 아래의 그림과 같이 격자모양 상자의 칸에 하나씩 넣은 다음, 상자들을 수직으로 쌓아 올려서 창고에 보관한다.</p>

<p style="text-align: center;"><img alt="" src="https://u.acmicpc.net/c3f3343d-c291-40a9-9fe3-59f792a8cae9/Screen%20Shot%202021-06-22%20at%202.49.11%20PM.png" style="width: 201px; height: 252px;"></p>

<p>창고에 보관되는 토마토들 중에는 잘 익은 것도 있지만, 아직 익지 않은 토마토들도 있을 수 있다. 보관 후 하루가 지나면, 익은 토마토들의 인접한 곳에 있는 익지 않은 토마토들은 익은 토마토의 영향을 받아 익게 된다. 하나의 토마토에 인접한 곳은 위, 아래, 왼쪽, 오른쪽, 앞, 뒤 여섯 방향에 있는 토마토를 의미한다. 대각선 방향에 있는 토마토들에게는 영향을 주지 못하며, 토마토가 혼자 저절로 익는 경우는 없다고 가정한다. 철수는 창고에 보관된 토마토들이 며칠이 지나면 다 익게 되는지 그 최소 일수를 알고 싶어 한다.</p>

<p>토마토를 창고에 보관하는 격자모양의 상자들의 크기와 익은 토마토들과 익지 않은 토마토들의 정보가 주어졌을 때, 며칠이 지나면 토마토들이 모두 익는지, 그 최소 일수를 구하는 프로그램을 작성하라. 단, 상자의 일부 칸에는 토마토가 들어있지 않을 수도 있다.</p>

### 입력 

 <p>첫 줄에는 상자의 크기를 나타내는 두 정수 M,N과 쌓아올려지는 상자의 수를 나타내는 H가 주어진다. M은 상자의 가로 칸의 수, N은 상자의 세로 칸의 수를 나타낸다. 단, 2 ≤ M ≤ 100, 2 ≤ N ≤ 100, 1 ≤ H ≤ 100 이다. 둘째 줄부터는 가장 밑의 상자부터 가장 위의 상자까지에 저장된 토마토들의 정보가 주어진다. 즉, 둘째 줄부터 N개의 줄에는 하나의 상자에 담긴 토마토의 정보가 주어진다. 각 줄에는 상자 가로줄에 들어있는 토마토들의 상태가 M개의 정수로 주어진다. 정수 1은 익은 토마토, 정수 0 은 익지 않은 토마토, 정수 -1은 토마토가 들어있지 않은 칸을 나타낸다. 이러한 N개의 줄이 H번 반복하여 주어진다.</p>

<p>토마토가 하나 이상 있는 경우만 입력으로 주어진다.</p>

### 출력 

 <p>여러분은 토마토가 모두 익을 때까지 최소 며칠이 걸리는지를 계산해서 출력해야 한다. 만약, 저장될 때부터 모든 토마토가 익어있는 상태이면 0을 출력해야 하고, 토마토가 모두 익지는 못하는 상황이면 -1을 출력해야 한다.</p>

## 풀이 코드

```java
/**
 * 토마토 [골드5]
 * 3차원 배열 선언 시 int[][][] map = new int[z][x][y];
 * 1차원 열
 * 2차원 행, 열
 * 3차원 높이, 행, 열 
 */
import java.io.*;
import java.util.*;
public class Main {
	private static final int[] arx = {-1,1,0,0,0,0};
	private static final int[] ary = {0,0,-1,1,0,0};
	private static final int[] arz = {0,0,0,0,-1,1};
	public static void main(String[] args) throws IOException {
		var br = new BufferedReader(new InputStreamReader(System.in));
		var st = new StringTokenizer(br.readLine());
		int m = Integer.parseInt(st.nextToken()); // y
		int n = Integer.parseInt(st.nextToken()); // x
		int l = Integer.parseInt(st.nextToken()); // z
		int[][][] map = new int[l][n][m];
		boolean[][][] visited = new boolean[l][n][m];
		Queue<int[]> queue = new LinkedList<>();
		int[][][] start = new int[l][n][m];
		for(int i = 0; i < l; i++){
			for(int j = 0; j < n; j++){
				st = new StringTokenizer(br.readLine());
				for(int k = 0; k < m; k++){
					map[i][j][k] = Integer.parseInt(st.nextToken());
					if(map[i][j][k] == 1) {
						queue.add(new int [] {i, j, k});
						map[i][j][k] = 0;
						visited[i][j][k] = true;
						start[i][j][k] = 1;
					}
					else if(map[i][j][k] == -1) visited[i][j][k] = true;
				}
			}
		}
		while(!queue.isEmpty()){
			int[] cur = queue.poll();
			for(int i = 0; i < 6; i++) {
				int nz = cur[0] + arx[i];
				int nx = cur[1] + ary[i];
				int ny = cur[2] + arz[i];
				if(0 > nx || 0 > ny || 0 > nz) continue;
				if(n <= nx || m <= ny || l <= nz) continue;
				if(visited[nz][nx][ny]) continue;
				visited[nz][nx][ny] = true;
				map[nz][nx][ny] = map[cur[0]][cur[1]][cur[2]] + 1;
				queue.add(new int [] {nz, nx, ny});
			}
		}
		int answer = 0;
		for(int i = 0; i < l; i++) {
			for(int j = 0; j < n; j++) {
				for(int k = 0; k < m; k++) {
					if(map[i][j][k] == -1) continue; // 벽
					if(map[i][j][k] == 0 && start[i][j][k] == 0) {
						System.out.println(-1);
						return;
					}
					answer = Math.max(answer, map[i][j][k]);
				}
			}
		}
		System.out.println(answer);
	}
}
```
