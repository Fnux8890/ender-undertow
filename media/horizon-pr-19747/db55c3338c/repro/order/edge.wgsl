fn post(input: PostInput) -> vec4<f32> {
    return vec4<f32>(vec3<f32>(step(0.31, input.uv.x)), 1.0);
}
