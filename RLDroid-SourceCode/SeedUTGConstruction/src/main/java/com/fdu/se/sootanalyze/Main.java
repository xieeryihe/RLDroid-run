package com.fdu.se.sootanalyze;

import Jama.Matrix;
import Jama.SingularValueDecomposition;
// import com.fdu.se.sootanalyze.dao.EdgeDao;
// import com.fdu.se.sootanalyze.dao.TransitionGraphDao;
// import com.fdu.se.sootanalyze.dao.WidgetDao;
// import com.fdu.se.sootanalyze.dao.WindowNodeDao;
import com.fasterxml.jackson.databind.ObjectMapper;
import com.fasterxml.jackson.databind.SerializationFeature;
import com.fdu.se.sootanalyze.model.*;
import com.fdu.se.sootanalyze.utils.FileUtil;
import com.fdu.se.sootanalyze.utils.LoadProperties;
import soot.SootClass;

import java.io.BufferedOutputStream;
import java.io.File;
import java.io.IOException;
import java.io.OutputStream;
import java.io.PrintStream;
import java.text.SimpleDateFormat;
import java.util.ArrayList;
import java.util.Date;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.Path;
import java.nio.file.Paths;
import java.nio.file.StandardOpenOption;

public class Main {
    public static void main(String[] args) {
        SootAnalyze sootAnalyze = new SootAnalyze();
        String inputApkPaths = LoadProperties.get("INPUTAPKPATH");
        List<String> apkPaths = FileUtil.getApkPaths(inputApkPaths);
        ObjectMapper objectMapper = createObjectMapper();
        String timestamp = new SimpleDateFormat("yyyy-MM-dd_HH-mm-ss").format(new Date());
        Path runOutputDir = Paths.get("output", "task_" + timestamp);
        try {
            Files.createDirectories(runOutputDir);
        } catch (IOException e) {
            throw new RuntimeException("Failed to prepare output directory: " + runOutputDir, e);
        }

        for(String apkPath:apkPaths){
            // 为每个APK创建独立的日志文件
            String apkFileName = new File(apkPath).getName();
            String apkBaseName = apkFileName.substring(0, apkFileName.lastIndexOf('.'));
            Path apkLogFile = runOutputDir.resolve(apkBaseName + "_log.txt");
            PrintStream logStream = null;
            PrintStream originalOut = System.out;
            PrintStream originalErr = System.err;
            
            try {
                logStream = redirectSystemStreamsForApk(apkLogFile, originalOut, originalErr);
            } catch (IOException e) {
                System.err.println("Failed to create log file for APK: " + apkPath);
                e.printStackTrace();
            }
            
            long startTime = System.currentTimeMillis();
            System.out.println("\n========================================");
            System.out.println("Processing APK: " + apkPath);
            System.out.println("Time: " + new SimpleDateFormat("yyyy-MM-dd HH:mm:ss").format(new Date()));
            System.out.println("========================================");
            
            try {
                sootAnalyze.init(apkPath);
                List<WindowNode> nodes = sootAnalyze.analyse();
                sootAnalyze.analyseDependencies(nodes);
                TransitionGraph g = sootAnalyze.generateTransitionGraph(nodes);
                long endTime = System.currentTimeMillis();
                long executeTime = endTime - startTime;
                int nodeCount = g.getNodes() == null ? 0 : g.getNodes().size();
                int edgeCount = g.getEdges() == null ? 0 : g.getEdges().size();
                try {
                    Path outputFile = writeResultAsJson(runOutputDir, apkPath, executeTime, nodeCount, edgeCount, g, objectMapper);
                    System.out.println("✓ Analysis completed successfully!");
                    System.out.println("  Result saved to: " + outputFile.toAbsolutePath());
                } catch (IOException ioException) {
                    System.err.println("Failed to write analysis result for: " + apkPath);
                    ioException.printStackTrace();
                }
            } catch (RuntimeException e) {
                System.err.println("✗ Failed to analyze APK: " + apkPath);
                System.err.println("  Error: " + e.getMessage());
                e.printStackTrace();
            } catch (Exception e) {
                System.err.println("✗ Unexpected error analyzing APK: " + apkPath);
                System.err.println("  Error: " + e.getMessage());
                e.printStackTrace();
            } finally {
                // 恢复标准输出并关闭日志流
                if (logStream != null) {
                    System.out.flush();
                    System.err.flush();
                    System.setOut(originalOut);
                    System.setErr(originalErr);
                    logStream.close();
                }
            }
        }
        
        System.out.println("\n========================================");
        System.out.println("All APK processing completed!");
        System.out.println("Check output directory: " + runOutputDir.toAbsolutePath());
        System.out.println("========================================");

//        List<String> apkPaths = FileUtil.getApkPaths("E:\\E_backup\\AndroidTesting\\test app\\accessibility");
//        List<WindowNode> nodes = new ArrayList<>();
//        for(String apkPath:apkPaths){
//            sootAnalyze.init(apkPath);
//            List<SootClass> acts = sootAnalyze.getActivities();
//            for(SootClass act:acts){
//                List<String> words = sootAnalyze.getWindowWords(act);
//                WindowNode node = new WindowNode();
//                node.setWindowWords(words);
//                node.setName(act.getShortName());
//                nodes.add(node);
//                System.out.println("act name: " + act.getName());
//                for(int i=0;i<words.size();i++){
//                    System.out.print(words.get(i) + " ");
//                    if(i%6==0){
//                        System.out.println();
//                    }
//                }
//                System.out.println();
//            }
//
//            List<String> query = new ArrayList<>();
//            query.add("search");
//            query.add("title");
//            query.add("article");
//            TopicExtractor extractor = new TopicExtractor();
//            extractor.initDictionary(nodes);
//            Matrix matrix = extractor.createMatrix(nodes);
//            extractor.printMatrix(matrix);
//            System.out.println("*************************");
//            SingularValueDecomposition decomposition = matrix.svd();
//            Matrix u = decomposition.getU();
//            Matrix s = decomposition.getS();
//            Matrix v = decomposition.getV();
//            extractor.printMatrix(v);
//            Matrix queryMatrix = new Matrix(extractor.getInitQVector(query));
//            int dim = 9;
//            Matrix u_k = extractor.getSubMatrix(u,u.getRowDimension(),dim);
//            Matrix s_k = extractor.getSubMatrix(s,dim,dim);
//            Matrix queryVector = queryMatrix.times(u_k).times(s_k.inverse());
//            List<Double> v1 = extractor.getVector(queryVector,0,dim);
//            for(int i=0;i<9;i++){
//                List<Double> v_d = extractor.getVector(v,i,dim);
//                double sim = extractor.cos(v1,v_d,dim);
//                System.out.println(sim);
//            }
//        }
    }

    private static ObjectMapper createObjectMapper() {
        ObjectMapper mapper = new ObjectMapper();
        mapper.enable(SerializationFeature.INDENT_OUTPUT);
        return mapper;
    }

    private static Path writeResultAsJson(Path outputDir, String apkPath, long executeTime, int nodeCount, int edgeCount,
                                          TransitionGraph graph, ObjectMapper objectMapper) throws IOException {
        Map<String, Object> payload = new LinkedHashMap<>();
        payload.put("apkPath", apkPath);
        payload.put("analysisTimeMillis", executeTime);
        payload.put("nodeCount", nodeCount);
        payload.put("edgeCount", edgeCount);
        payload.put("graph", buildGraphPayload(graph));

        Files.createDirectories(outputDir);
        String baseName = new File(apkPath).getName();
        int extensionIndex = baseName.lastIndexOf('.');
        if (extensionIndex > 0) {
            baseName = baseName.substring(0, extensionIndex);
        }
        Path outputFile = outputDir.resolve(baseName + ".json");
        objectMapper.writeValue(outputFile.toFile(), payload);
        return outputFile;
    }

    private static Map<String, Object> buildGraphPayload(TransitionGraph graph) {
        Map<String, Object> graphPayload = new LinkedHashMap<>();
        graphPayload.put("nodes", buildNodePayload(graph.getNodes()));
        graphPayload.put("edges", buildEdgePayload(graph.getEdges()));
        return graphPayload;
    }

    private static List<Map<String, Object>> buildNodePayload(List<WindowNode> nodes) {
        List<Map<String, Object>> serializedNodes = new ArrayList<>();
        if (nodes == null) {
            return serializedNodes;
        }
        for (WindowNode node : nodes) {
            Map<String, Object> nodeEntry = new LinkedHashMap<>();
            nodeEntry.put("id", node.getId());
            nodeEntry.put("name", node.getName());
            nodeEntry.put("label", node.getLabel());
            nodeEntry.put("type", node.getType());
            nodeEntry.put("hasOptionsMenu", node.getHasOptionsMenu());
            nodeEntry.put("hasSysEventCb", node.getHasSysEventCb());
            nodeEntry.put("windowWords", node.getWindowWords());
            nodeEntry.put("sysEventCallbacks", node.getSysEventCbs());
            nodeEntry.put("widgetCount", node.getWidgets() == null ? 0 : node.getWidgets().size());
            serializedNodes.add(nodeEntry);
        }
        return serializedNodes;
    }

    private static List<Map<String, Object>> buildEdgePayload(List<TransitionEdge> edges) {
        List<Map<String, Object>> serializedEdges = new ArrayList<>();
        if (edges == null) {
            return serializedEdges;
        }
        for (TransitionEdge edge : edges) {
            Map<String, Object> edgeEntry = new LinkedHashMap<>();
            edgeEntry.put("id", edge.getId());
            edgeEntry.put("type", edge.getType());
            edgeEntry.put("label", edge.getLabel());
            edgeEntry.put("sourceId", edge.getSource() == null ? null : edge.getSource().getId());
            edgeEntry.put("targetId", edge.getTarget() == null ? null : edge.getTarget().getId());
            edgeEntry.put("sourceName", edge.getSource() == null ? null : edge.getSource().getName());
            edgeEntry.put("targetName", edge.getTarget() == null ? null : edge.getTarget().getName());
            edgeEntry.put("widget", buildWidgetPayload(edge.getWidget()));
            serializedEdges.add(edgeEntry);
        }
        return serializedEdges;
    }

    private static Map<String, Object> buildWidgetPayload(Widget widget) {
        if (widget == null) {
            return null;
        }
        Map<String, Object> widgetEntry = new LinkedHashMap<>();
        widgetEntry.put("id", widget.getId());
        widgetEntry.put("widgetType", widget.getWidgetType());
        widgetEntry.put("widgetId", widget.getWidgetId());
        widgetEntry.put("widgetText", widget.getWidgetText());
        widgetEntry.put("event", widget.getEvent());
        widgetEntry.put("eventMethod", widget.getEventMethod());
        widgetEntry.put("listenerName", widget.getListenerName());
        widgetEntry.put("layoutRegister", widget.getLayoutRegister());
        return widgetEntry;
    }

    private static PrintStream redirectSystemStreamsForApk(Path logFile, PrintStream originalOut, PrintStream originalErr) throws IOException {
        Files.createDirectories(logFile.getParent());
        OutputStream fileOutputStream = Files.newOutputStream(logFile, StandardOpenOption.CREATE, StandardOpenOption.TRUNCATE_EXISTING, StandardOpenOption.WRITE);
        PrintStream filePrintStream = new PrintStream(new BufferedOutputStream(fileOutputStream), true, StandardCharsets.UTF_8.name());

        PrintStream teeOut = new PrintStream(new MultiOutputStream(originalOut, filePrintStream), true, StandardCharsets.UTF_8.name());
        PrintStream teeErr = new PrintStream(new MultiOutputStream(originalErr, filePrintStream), true, StandardCharsets.UTF_8.name());

        System.setOut(teeOut);
        System.setErr(teeErr);
        
        return filePrintStream;
    }

    private static class MultiOutputStream extends OutputStream {
        private final List<OutputStream> delegates = new ArrayList<>();

        MultiOutputStream(OutputStream... outputs) {
            for (OutputStream output : outputs) {
                if (output != null) {
                    delegates.add(output);
                }
            }
            if (delegates.isEmpty()) {
                throw new IllegalArgumentException("At least one output stream is required");
            }
        }

        @Override
        public void write(int b) throws IOException {
            for (OutputStream delegate : delegates) {
                delegate.write(b);
            }
        }

        @Override
        public void write(byte[] b) throws IOException {
            write(b, 0, b.length);
        }

        @Override
        public void write(byte[] b, int off, int len) throws IOException {
            for (OutputStream delegate : delegates) {
                delegate.write(b, off, len);
            }
        }

        @Override
        public void flush() throws IOException {
            for (OutputStream delegate : delegates) {
                delegate.flush();
            }
        }

        @Override
        public void close() throws IOException {
            flush();
        }
    }
}
