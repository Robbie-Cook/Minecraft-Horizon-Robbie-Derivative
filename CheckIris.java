// GPL-3.0-only. Run with a JDK 17+ using java CheckIris.java original.zip output.zip
import java.nio.file.*;
import java.util.*;
import java.util.zip.*;

class CheckIris {
    static Set<String> names(ZipFile zip) {
        var result = new HashSet<String>();
        zip.stream().forEach(e -> {
            if (!result.add(e.getName())) throw new IllegalArgumentException("Duplicate ZIP entry");
        });
        return result;
    }

    public static void main(String[] args) throws Exception {
        if (args.length != 2) throw new IllegalArgumentException("Pass original.zip and output.zip");
        var fog = "shaders/lib/Atmosphere/VolumetricFog.glsl";
        try (var source = new ZipFile(args[0]);
             var result = new ZipFile(args[1]);
             var fs = FileSystems.newFileSystem(Path.of(args[1]), Map.of())) {
            var entries = names(source);
            var actual = names(result);
            boolean standalone = actual.remove("ATMOSPHERE.txt");
            if (!entries.equals(actual)) throw new Exception("Different archive layout");
            var edits = new HashSet<>(Set.of(fog));
            if (standalone) {
                edits.add("shaders/shaders.properties");
                edits.add("shaders/Settings.glsl");
                String notice = Files.readString(fs.getPath("/ATMOSPHERE.txt"));
                if (notice.startsWith("Horizon Atmosphere 0.1.1 for Iris") ||
                    notice.startsWith("Minecraft Horizon Robbie Derivative ")) {
                    edits.add("shaders/lib/Surface/Parallax.glsl");
                    edits.add("shaders/lib/Surface/ScreenSpaceReflections.glsl");
                }
                if (notice.startsWith("Minecraft Horizon Robbie Derivative ")) {
                    edits.add("shaders/program/Gbuffers/Water.frag");
                }
                String props = Files.readString(fs.getPath("/shaders/shaders.properties"));
                if (!props.contains("profile.Storybook = ") || !props.contains("TESSELLATION_SHADERS"))
                    throw new Exception("Missing Storybook or Java terrain support");
            }
            for (var entry : entries) {
                if (entry.endsWith("/")) continue;
                try (var input = source.getInputStream(source.getEntry(entry))) {
                    boolean changed = !Arrays.equals(input.readAllBytes(), Files.readAllBytes(fs.getPath("/" + entry)));
                    if (changed != edits.contains(entry)) throw new Exception("Unexpected change status for " + entry);
                }
            }
            for (var world : List.of("world0", "world1", "world-1")) {
                var shader = Files.readString(fs.getPath("/shaders/" + world + "/composite.fsh"));
                if (!shader.startsWith("#version")) throw new Exception("Missing GLSL header in " + world);
                if (world.equals("world0") && !shader.contains("/lib/Atmosphere/VolumetricFog.glsl"))
                    throw new Exception("Overworld fog include missing");
            }
            if (!Files.readString(fs.getPath("/" + fog)).contains("if (rayStep.y >= 0.0) break;"))
                throw new Exception("Missing fog exit");
            if (!Files.readString(fs.getPath("/shaders/shaders.properties")).contains("iris.features.required"))
                throw new Exception("Missing Iris requirements");
            System.out.println("Verified " + names(result).size() + " ZIP entries and three dimension entry points.");
        }
    }
}
