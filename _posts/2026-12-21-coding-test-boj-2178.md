---
layout: post
title: "미로 탐색 - 2178"
date: 2026-12-21 14:14:47 +0900
permalink: /coding-test/posts/boj-2178/
categories: ["코딩테스트", "백준"]
tags: ["백준", "Silver I"]
description: "백준 2178번 문제 풀이 (Silver I)"
coding_test_id: "boj-2178"
---
이 글은 [jeus1998/coding-test](https://github.com/jeus1998/coding-test/tree/main/%EB%B0%B1%EC%A4%80/Silver/2178.%E2%80%85%EB%AF%B8%EB%A1%9C%E2%80%85%ED%83%90%EC%83%89) 저장소의 풀이를 자동으로 가져온 기록입니다. 원본은 [Java 파일](https://github.com/jeus1998/coding-test/blob/main/%EB%B0%B1%EC%A4%80/Silver/2178.%E2%80%85%EB%AF%B8%EB%A1%9C%E2%80%85%ED%83%90%EC%83%89/%EB%AF%B8%EB%A1%9C%E2%80%85%ED%83%90%EC%83%89.java)에서 확인할 수 있습니다.

## 문제

### 문제 설명

<p>N×M크기의 배열로 표현되는 미로가 있다.</p>

<table class="table table-bordered" style="width:18%">
<tbody>
<tr>
<td style="width:3%">1</td>
<td style="width:3%">0</td>
<td style="width:3%">1</td>
<td style="width:3%">1</td>
<td style="width:3%">1</td>
<td style="width:3%">1</td>
</tr>
<tr>
<td>1</td>
<td>0</td>
<td>1</td>
<td>0</td>
<td>1</td>
<td>0</td>
</tr>
<tr>
<td>1</td>
<td>0</td>
<td>1</td>
<td>0</td>
<td>1</td>
<td>1</td>
</tr>
<tr>
<td>1</td>
<td>1</td>
<td>1</td>
<td>0</td>
<td>1</td>
<td>1</td>
</tr>
</tbody>
</table>

<p>미로에서 1은 이동할 수 있는 칸을 나타내고, 0은 이동할 수 없는 칸을 나타낸다. 이러한 미로가 주어졌을 때, (1, 1)에서 출발하여 (N, M)의 위치로 이동할 때 지나야 하는 최소의 칸 수를 구하는 프로그램을 작성하시오. 한 칸에서 다른 칸으로 이동할 때, 서로 인접한 칸으로만 이동할 수 있다.</p>

<p>위의 예에서는 15칸을 지나야 (N, M)의 위치로 이동할 수 있다. 칸을 셀 때에는 시작 위치와 도착 위치도 포함한다.</p>

### 입력 

 <p>첫째 줄에 두 정수 N, M(2 ≤ N, M ≤ 100)이 주어진다. 다음 N개의 줄에는 M개의 정수로 미로가 주어진다. 각각의 수들은 <strong>붙어서</strong> 입력으로 주어진다.</p>

### 출력 

 <p>첫째 줄에 지나야 하는 최소의 칸 수를 출력한다. 항상 도착위치로 이동할 수 있는 경우만 입력으로 주어진다.</p>

## 풀이 코드

```java
import java.io.*;
import java.util.*;
public class Main {
	private static final int [] arx = {-1,1,0,0};
	private static final int [] ary = {0,0,-1,1};
	public static void main(String[] args) throws IOException {
		var br = new BufferedReader(new InputStreamReader(System.in));
		var st = new StringTokenizer(br.readLine());
		int n = Integer.parseInt(st.nextToken());
		int m = Integer.parseInt(st.nextToken());
		boolean[][] visited = new boolean[n][m];
		int [][] map = new int[n][m];
		for(int i = 0; i < n; i++) {
			char[] line = br.readLine().toCharArray();
			for(int j = 0; j < m; j++) {
				map[i][j] = Integer.parseInt(Character.toString(line[j]));
			}
		}
		Queue<int[]> queue = new LinkedList<>();
		queue.add(new int[] {0, 0});
		visited[0][0] = true;
		while(!queue.isEmpty()) {
			int [] cur = queue.poll();
			int x = cur[0];
			int y = cur[1];
			for(int i = 0; i < 4; i++) {
				int nx = x + arx[i];
				int ny = y + ary[i];
				if(0 > nx || 0 > ny || n <= nx || m <= ny) continue;
				if(visited[nx][ny] || map[nx][ny] == 0) continue;
				visited[nx][ny] = true;
				map[nx][ny] = map[x][y] + 1;
				queue.add(new int[] {nx, ny});
			}
		}
		System.out.println(map[n - 1][m - 1]);
	}
}
```
