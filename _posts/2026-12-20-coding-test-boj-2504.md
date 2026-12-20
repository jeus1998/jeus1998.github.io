---
layout: post
title: "괄호의 값 - 2504"
date: 2026-12-20 16:18:33 +0900
permalink: /coding-test/posts/boj-2504/
categories: ["코딩테스트", "백준"]
tags: ["백준", "Gold V"]
description: "백준 2504번 문제 풀이 (Gold V)"
coding_test_id: "boj-2504"
---
이 글은 [jeus1998/coding-test](https://github.com/jeus1998/coding-test/tree/main/%EB%B0%B1%EC%A4%80/Gold/2504.%E2%80%85%EA%B4%84%ED%98%B8%EC%9D%98%E2%80%85%EA%B0%92) 저장소의 풀이를 자동으로 가져온 기록입니다. 원본은 [Java 파일](https://github.com/jeus1998/coding-test/blob/main/%EB%B0%B1%EC%A4%80/Gold/2504.%E2%80%85%EA%B4%84%ED%98%B8%EC%9D%98%E2%80%85%EA%B0%92/%EA%B4%84%ED%98%B8%EC%9D%98%E2%80%85%EA%B0%92.java)에서 확인할 수 있습니다.

## 문제

### 문제 설명

<p>4개의 기호 ‘<code>(</code>’, ‘<code>)</code>’, ‘<code>[</code>’, ‘<code>]</code>’를 이용해서 만들어지는 괄호열 중에서 올바른 괄호열이란 다음과 같이 정의된다.</p>

<ol>
<li>한 쌍의 괄호로만 이루어진 ‘<code>()</code>’와 ‘<code>[]</code>’는 올바른 괄호열이다. </li>
<li>만일 <code>X</code>가 올바른 괄호열이면 ‘<code>(X)</code>’이나 ‘<code>[X]</code>’도 모두 올바른 괄호열이 된다. </li>
<li><code>X</code>와 <code>Y</code> 모두 올바른 괄호열이라면 이들을 결합한 <code>XY</code>도 올바른 괄호열이 된다.</li>
</ol>

<p>예를 들어 ‘<code>(()[[]])</code>’나 ‘<code>(())[][]</code>’ 는 올바른 괄호열이지만 ‘<code>([)]</code>’ 나 ‘<code>(()()[]</code>’ 은 모두 올바른 괄호열이 아니다. 우리는 어떤 올바른 괄호열 <code>X</code>에 대하여 그 괄호열의 값(괄호값)을 아래와 같이 정의하고 값(<code>X</code>)로 표시한다. </p>

<ol>
<li>‘<code>()</code>’ 인 괄호열의 값은 2이다.</li>
<li>‘<code>[]</code>’ 인 괄호열의 값은 3이다.</li>
<li>‘<code>(X)</code>’ 의 괄호값은 2×값(<code>X</code>) 으로 계산된다.</li>
<li>‘<code>[X]</code>’ 의 괄호값은 3×값(<code>X</code>) 으로 계산된다.</li>
<li>올바른 괄호열 <code>X</code>와 <code>Y</code>가 결합된 <code>XY</code>의 괄호값은 값(<code>XY</code>)= 값(<code>X</code>)+값(<code>Y</code>) 로 계산된다.</li>
</ol>

<p>예를 들어 ‘<code>(()[[]])([])</code>’ 의 괄호값을 구해보자. ‘<code>()[[]]</code>’ 의 괄호값이 2 + 3×3=11 이므로 ‘<code>(()[[]])</code>’의 괄호값은 2×11=22 이다. 그리고 ‘<code>([])</code>’의 값은 2×3=6 이므로 전체 괄호열의 값은 22 + 6 = 28 이다.</p>

<p>여러분이 풀어야 할 문제는 주어진 괄호열을 읽고 그 괄호값을 앞에서 정의한대로 계산하여 출력하는 것이다. </p>

### 입력 

 <p>첫째 줄에 괄호열을 나타내는 문자열(스트링)이 주어진다. 단 그 길이는 1 이상, 30 이하이다.</p>

### 출력 

 <p>첫째 줄에 그 괄호열의 값을 나타내는 정수를 출력한다. 만일 입력이 올바르지 못한 괄호열이면 반드시 0을 출력해야 한다. </p>

## 풀이 코드

```java
import java.io.*;
import java.util.*;
public class Main {
	public static void main(String[] args) throws IOException {
		var br = new BufferedReader(new InputStreamReader(System.in));
		String data = br.readLine();
		char [] input = data.toCharArray();
		if(!isValid(input)) {
			System.out.println(0);
			return;
		}
		Stack<String> stack = new Stack<>();
		for(int i = 0; i < input.length; i++) {
			if(stack.isEmpty()) {
				stack.push(Character.toString(input[i]));
			}
			else if(stack.peek().equals("(") && input[i] == ')') {
				stack.pop();
				stack.push("2");
			}
			else if(stack.peek().equals("[") && input[i] == ']') {
				stack.pop();
				stack.push("3");
			}
			else if(input[i] == ')') {
				int temp = 0;
				while(!stack.peek().equals("(")) {
					temp += Integer.parseInt(stack.pop());
				}
				stack.pop();
				stack.push(Integer.toString(temp * 2));
			}
			else if(input[i] == ']') {
				int temp = 0;
				while(!stack.peek().equals("[")) {
					temp += Integer.parseInt(stack.pop());
				}
				stack.pop();
				stack.push(Integer.toString(temp * 3));
			}
			else stack.push(Character.toString(input[i]));
		}
		int answer = 0;
		while(!stack.isEmpty()) {
			answer += Integer.parseInt(stack.pop());
		}
		System.out.println(answer);
	}
	// 올바른 괄호인지 체크
	private static boolean isValid(char [] input) {
		Stack<Character> stack = new Stack<>();
		for(int i = 0; i < input.length; i++) {
			if(stack.isEmpty()) {
				stack.push(input[i]);
				continue;
			}
			if(stack.peek() == '(' && input[i] == ')') {
				stack.pop();
				continue;
			}
			if(stack.peek() == '[' && input[i] == ']') {
				stack.pop();
				continue;
			}
			stack.push(input[i]);
		}
		return stack.isEmpty();
	}
}
```
