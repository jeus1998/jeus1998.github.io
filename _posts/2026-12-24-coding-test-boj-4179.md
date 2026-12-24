---
layout: post
title: "불! - 4179"
date: 2026-12-24 12:30:37 +0900
permalink: /coding-test/posts/boj-4179/
categories: ["코딩테스트", "백준"]
tags: ["백준", "Gold III"]
description: "백준 4179번 문제 풀이 (Gold III)"
coding_test_id: "boj-4179"
---
이 글은 [jeus1998/coding-test](https://github.com/jeus1998/coding-test/tree/main/%EB%B0%B1%EC%A4%80/Gold/4179.%E2%80%85%EB%B6%88%EF%BC%81) 저장소의 풀이를 자동으로 가져온 기록입니다. 원본은 [Java 파일](https://github.com/jeus1998/coding-test/blob/main/%EB%B0%B1%EC%A4%80/Gold/4179.%E2%80%85%EB%B6%88%EF%BC%81/%EB%B6%88%EF%BC%81.java)에서 확인할 수 있습니다.

## 문제

### 문제 설명

<p>지훈이는 미로에서 일을 한다. 지훈이를 미로에서 탈출하도록 도와주자!</p>

<p>미로에서의 지훈이의 위치와 불이 붙은 위치를 감안해서 지훈이가 불에 타기전에 탈출할 수 있는지의 여부, 그리고 얼마나 빨리 탈출할 수 있는지를 결정해야한다.</p>

<p>지훈이와 불은 매 분마다 한칸씩 수평또는 수직으로(비스듬하게 이동하지 않는다)  이동한다. </p>

<p>불은 각 지점에서 네 방향으로 확산된다. </p>

<p>지훈이는 미로의 가장자리에 접한 공간에서 탈출할 수 있다. </p>

<p>지훈이와 불은 벽이 있는 공간은 통과하지 못한다.</p>

### 입력 

 <p>입력의 첫째 줄에는 공백으로 구분된 두 정수 R과 C가 주어진다. 단, 1 ≤ R, C ≤ 1000 이다. R은 미로 행의 개수, C는 열의 개수이다.</p>

<p>다음 입력으로 R줄동안 각각의 미로 행이 주어진다.</p>

<p> 각각의 문자들은 다음을 뜻한다.</p>

<ul>
<li>#: 벽</li>
<li>.: 지나갈 수 있는 공간</li>
<li>J: 지훈이의 미로에서의 초기위치 (지나갈 수 있는 공간)</li>
<li>F: 불이 난 공간</li>
</ul>

<p>J는 입력에서 하나만 주어진다.</p>

### 출력 

 <p>지훈이가 불이 도달하기 전에 미로를 탈출 할 수 없는 경우 IMPOSSIBLE 을 출력한다.</p>

<p>지훈이가 미로를 탈출할 수 있는 경우에는 가장 빠른 탈출시간을 출력한다. </p>

## 풀이 코드

```java
import java.io.*;
import java.util.*;
public class Main {
	public static void main(String[] args) throws IOException {
		var br = new BufferedReader(new InputStreamReader(System.in));
		var st = new StringTokenizer(br.readLine());
		int n = Integer.parseInt(st.nextToken()); // 행
		int m = Integer.parseInt(st.nextToken()); // 열
		int[][] fire = new int[n][m]; // 불이 이동
		int[][] move = new int[n][m]; // 지훈이가 이동

		ArrayList<int[]> jihun =  new ArrayList<>();
		ArrayList<int[]> fireStart = new ArrayList<>();

		// 초기 데이터 삽입
		for(int i = 0; i < n; i++) {
			char[] inputs = br.readLine().toCharArray();
			for(int j = 0; j < m; j++) {
				switch(inputs[j]) {
					case '#' -> {
						fire[i][j] = -1;
						move[i][j] = -1;
					}
					case 'J' -> {
						jihun.add(new int[] {i, j});
						fire[i][j] = n * m;
					}
					case 'F' -> {
						fireStart.add(new int[] {i, j});
						move[i][j] = n * m;
					}
					default -> {
						fire[i][j] = n * m;
						move[i][j] = n * m;
					}
				}
			}
		}
		bfs(jihun, move, n, m);
		bfs(fireStart, fire, n, m);
		int answer = Integer.MAX_VALUE;
		for(int i = 0; i < n; i++) {
			for(int j = 0; j < m; j++) {
				if(move[i][j] == -1 || move[i][j] == n * m) continue;
				if(move[i][j] >= fire[i][j]) continue;
				if(i == 0 || j == 0 || i == n - 1 || j == m - 1) {
					answer = Math.min(answer, move[i][j]);
				}
			}
		}
		if(answer == Integer.MAX_VALUE)
			System.out.println("IMPOSSIBLE");
		else System.out.println(answer + 1);
	}
	private static final int [] arx = {0,0,-1,1};
	private static final int [] ary = {-1,1,0,0};

	private static void bfs(ArrayList<int[]> startPoints, int[][] board, int n, int m) {
		Queue<int[]> q = new LinkedList<>(startPoints);
		while (!q.isEmpty()) {
			int[] cur = q.poll();
			for(int i = 0; i < 4; i++) {
				int nx = cur[0] + arx[i];
				int ny = cur[1] + ary[i];
				if(nx < 0 || ny < 0 || nx >= n || ny >= m) continue;
				if(board[nx][ny] == -1) continue;
				if(board[nx][ny] <= board[cur[0]][cur[1]] + 1) continue;
				board[nx][ny] = board[cur[0]][cur[1]] + 1;
				q.add(new int[] {nx, ny});
			}
		}
	}
}
```
